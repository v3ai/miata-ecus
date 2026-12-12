#!/usr/bin/env python3
"""The shop's checkout service for singularityboards.com: PayPal orders, stock and the order list. Python 3.8+, no packages.

The web pages are static; only /api/ comes here (nginx.conf.example). The browser sends which boards and how many. Prices,
shipping and stock are decided here, from ../products/products.json, shop.json and the database, never by the browser.

  server.py serve                 run the service on 127.0.0.1:8791 (SHOP_PORT)
  server.py stock                 list the stock
  server.py stock 9697 3          set it: boards for one year (8993, 9495, 9697, 9900, 0105), or `kit` (sets of kit parts)
  server.py orders [all]          paid orders waiting to ship (or every order)
  server.py shipped SB-...        mark one as shipped
  server.py restock SB-...        put a refunded or cancelled order's boards back in stock
  server.py check                 what is still missing before the shop can open, and whether PayPal accepts the credentials

Environment: PAYPAL_CLIENT_ID, PAYPAL_SECRET, PAYPAL_ENV (sandbox, the default, or live), SHOP_DB (the SQLite file).
To try the whole thing on your own computer, SHOP_SITE=<built site> makes `serve` hand out the pages too.
The address and name of a buyer stay at PayPal: the database holds the order number, what was bought and PayPal's ids.
"""
import base64
import contextlib
import json
import mimetypes
import os
import re
import secrets
import sqlite3
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PRODUCTS = os.environ.get('SHOP_PRODUCTS', os.path.join(HERE, '..', 'products', 'products.json'))
CONFIG = os.environ.get('SHOP_CONFIG', os.path.join(HERE, 'shop.json'))
DB = os.environ.get('SHOP_DB', os.path.join(HERE, 'shop.sqlite3'))
API = {'sandbox': 'https://api-m.sandbox.paypal.com', 'live': 'https://api-m.paypal.com'}
STUCK = 600      # s: a capture PayPal has not carried out by then will not happen
PAYPAL_ID = re.compile(r'^[A-Z0-9]{5,40}$')


class Refused(Exception):
    """An answer for the buyer: HTTP status, a code for the page, a sentence."""
    def __init__(self, status, code, text):
        super().__init__(text)
        self.status, self.code, self.text = status, code, text


class PayPalError(Exception):
    def __init__(self, status, issue, text=''):
        super().__init__(f'PayPal {status} {issue} {text}')
        self.status, self.issue = status, issue      # status 0: no answer, so the outcome is unknown


# ---------- shop data ----------
def cents(s):
    whole, _, part = str(s).partition('.')
    return int(whole) * 100 + int((part + '00')[:2])


def dollars(c):
    return f'{c // 100}.{c % 100:02d}'


def config():
    with open(CONFIG, encoding='utf-8') as f:
        return json.load(f)


def catalog():
    """sku -> title, price in cents, and the stock it uses up"""
    out = {}
    with open(PRODUCTS, encoding='utf-8') as f:
        for p in json.load(f):
            for v in p['variants']:
                out[v['sku']] = dict(title=f"{p['title']}, {v['title'].lower()}", price=cents(v['price']), uses=v['uses'],
                                     page=p['handle'], image=p['image'])
    return out


def missing(cfg):
    """What keeps the shop from opening"""
    out = []
    if not cfg.get('open'):
        out.append('"open" is false in shop.json')
    if cfg.get('payment_links'):
        out.append('the shop sells through "payment_links" in shop.json')
    for k in ('contact_email', 'ships_within_days', 'returns_days'):
        if cfg.get(k) is None:
            out.append(f'"{k}" is not set in shop.json')
    if not cfg.get('shipping') or any(v is None for v in cfg['shipping'].values()):
        out.append('"shipping" has no price for a country in shop.json')
    if not os.environ.get('PAYPAL_CLIENT_ID') or not os.environ.get('PAYPAL_SECRET'):
        out.append('PAYPAL_CLIENT_ID / PAYPAL_SECRET are not set')
    if env() not in API:
        out.append('PAYPAL_ENV must be sandbox or live')
    return out


def env():
    return os.environ.get('PAYPAL_ENV', 'sandbox')


# ---------- database ----------
@contextlib.contextmanager
def db():
    """One transaction, holding the write lock from the start, so two buyers cannot take the same last board"""
    c = sqlite3.connect(DB, timeout=20, isolation_level=None)
    c.row_factory = sqlite3.Row
    try:
        c.execute('CREATE TABLE IF NOT EXISTS stock (item TEXT PRIMARY KEY, qty INTEGER NOT NULL CHECK (qty >= 0))')
        c.execute('CREATE TABLE IF NOT EXISTS orders (id TEXT PRIMARY KEY, paypal_id TEXT UNIQUE, env TEXT, state TEXT NOT NULL, '
                  'items TEXT NOT NULL, country TEXT, shipping INTEGER, total INTEGER, currency TEXT, capture_id TEXT, '
                  'created REAL, updated REAL)')
        c.execute('BEGIN IMMEDIATE')
        yield c
        c.execute('COMMIT')
    except BaseException:
        if c.in_transaction:
            c.execute('ROLLBACK')
        raise
    finally:
        c.close()


def stock():
    with db() as c:
        return {r['item']: r['qty'] for r in c.execute('SELECT item, qty FROM stock')}


def needs(items, cat):
    n = {}
    for sku, qty in items.items():
        for u in cat[sku]['uses']:
            n[u] = n.get(u, 0) + qty
    return n


def set_state(c, oid, state, capture=None):
    c.execute('UPDATE orders SET state = ?, capture_id = COALESCE(?, capture_id), updated = ? WHERE id = ?',
              (state, capture, time.time(), oid))


def give_back(c, order):
    for item, qty in json.loads(order['items'])['uses'].items():
        c.execute('UPDATE stock SET qty = qty + ? WHERE item = ?', (qty, item))


# ---------- PayPal ----------
class PayPal:
    def __init__(self):
        self.token, self.until, self.lock = None, 0, threading.Lock()

    def base(self):
        return os.environ.get('PAYPAL_API') or API[env()]          # PAYPAL_API: the tests' stand-in

    def send(self, method, path, headers, data):
        req = urllib.request.Request(self.base() + path, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read() or b'{}')
        except urllib.error.HTTPError as e:
            try:
                b = json.loads(e.read())
                issue = (b.get('details') or [{}])[0].get('issue') or b.get('name') or b.get('error') or ''
            except (ValueError, AttributeError):
                issue = ''
            # a 5xx may have gone through all the same
            raise PayPalError(0 if e.code >= 500 else e.code, issue) from None
        except (OSError, ValueError) as e:
            raise PayPalError(0, 'NO_ANSWER', type(e).__name__) from None

    def auth(self):
        with self.lock:
            if time.time() > self.until:
                key = f"{os.environ['PAYPAL_CLIENT_ID']}:{os.environ['PAYPAL_SECRET']}".encode()
                t = self.send('POST', '/v1/oauth2/token', {'Authorization': 'Basic ' + base64.b64encode(key).decode(),
                              'Content-Type': 'application/x-www-form-urlencoded'}, b'grant_type=client_credentials')
                self.token, self.until = t['access_token'], time.time() + t.get('expires_in', 300) - 60
            return self.token

    def call(self, method, path, body=None, request_id=None):
        h = {'Authorization': 'Bearer ' + self.auth(), 'Content-Type': 'application/json', 'Prefer': 'return=representation'}
        if request_id:
            h['PayPal-Request-Id'] = request_id       # the same id twice is carried out once
        return self.send(method, path, h, None if body is None else json.dumps(body).encode())


PP = PayPal()


def capture_of(order):
    """The payment in a PayPal order: (status, id), or (None, None)"""
    for u in order.get('purchase_units', []):
        for c in u.get('payments', {}).get('captures', []):
            return c.get('status'), c.get('id')
    return None, None


# ---------- what the pages ask for ----------
def shop():
    cfg, cat = config(), catalog()
    if missing(cfg):
        return {'open': False}
    have = stock()
    return dict(open=True, test=env() != 'live', currency=cfg['currency'], client_id=os.environ['PAYPAL_CLIENT_ID'],
                contact=cfg['contact_email'], max=cfg['max_per_order'],
                shipping={k: cents(v) for k, v in cfg['shipping'].items()},
                items={s: dict(title=i['title'], price=i['price'], page=i['page'], image=i['image'],
                               left=min([have.get(u, 0) for u in i['uses']] + [cfg['max_per_order']]))
                       for s, i in cat.items()})


def create(body):
    cfg, cat = config(), catalog()
    if missing(cfg):
        raise Refused(503, 'closed', 'The shop is closed.')
    items, country = body.get('items'), body.get('country')
    if not isinstance(items, dict) or not items or any(s not in cat for s in items):
        raise Refused(400, 'items', 'The cart has something in it that we do not sell.')
    if any(type(q) is not int or q < 1 for q in items.values()) or sum(items.values()) > cfg['max_per_order']:
        raise Refused(400, 'quantity', f"At most {cfg['max_per_order']} in one order. Write to us for more.")
    if country not in cfg['shipping']:
        raise Refused(400, 'country', 'We do not ship there yet.')
    use, have = needs(items, cat), stock()
    if any(have.get(u, 0) < n for u, n in use.items()):
        raise Refused(409, 'stock', 'Not enough left in stock for this cart.')
    ship, cur = cents(cfg['shipping'][country]), cfg['currency']
    goods = sum(cat[s]['price'] * q for s, q in items.items())
    oid = 'SB-' + time.strftime('%y%m%d') + '-' + ''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(6))
    amount = lambda c: {'currency_code': cur, 'value': dollars(c)}
    pp = PP.call('POST', '/v2/checkout/orders', {
        'intent': 'CAPTURE',
        'purchase_units': [{
            'invoice_id': oid, 'description': f'Order {oid}'[:127],
            'amount': dict(amount(goods + ship), breakdown={'item_total': amount(goods), 'shipping': amount(ship)}),
            'items': [{'name': cat[s]['title'][:127], 'sku': s, 'quantity': str(q), 'unit_amount': amount(cat[s]['price']),
                       'category': 'PHYSICAL_GOODS'} for s, q in items.items()]}],
        'application_context': {'brand_name': cfg['seller'], 'shipping_preference': 'GET_FROM_FILE', 'user_action': 'PAY_NOW'},
    }, request_id=oid)
    with db() as c:
        c.execute('DELETE FROM orders WHERE state = ? AND created < ?', ('created', time.time() - 7 * 86400))   # never paid
        c.execute('INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,NULL,?,?)',
                  (oid, pp['id'], env(), 'created', json.dumps({'items': items, 'uses': use}), country, ship, goods + ship, cur,
                   time.time(), time.time()))
    return {'id': pp['id'], 'order': oid}


def settle(order, pp):
    """Write down what PayPal says about an order whose stock is set aside; returns the new state"""
    status, cap = capture_of(pp)
    with db() as c:
        now = c.execute('SELECT * FROM orders WHERE id = ?', (order['id'],)).fetchone()
        if now['state'] not in ('capturing', 'pending'):
            return now['state']
        if status == 'COMPLETED':
            state = 'paid'
        elif status == 'PENDING':
            state = 'pending'
        elif status:                       # DECLINED, FAILED, REFUNDED before it was ever settled here
            state = 'failed'
            give_back(c, now)
        else:
            return now['state']
        set_state(c, order['id'], state, cap)
        return state


def release(order, state):
    with db() as c:
        now = c.execute('SELECT * FROM orders WHERE id = ?', (order['id'],)).fetchone()
        if now['state'] == 'capturing':
            give_back(c, now)
            set_state(c, order['id'], state)


def done(order, state):
    if state in ('paid', 'shipped'):
        return {'order': order['id'], 'state': 'paid'}
    if state == 'pending':
        return {'order': order['id'], 'state': 'pending'}
    raise Refused(402, 'declined', 'PayPal did not take the payment. Nothing was charged.')


def capture(pid):
    """The buyer has approved: check the order, set the stock aside, take the payment"""
    with db() as c:
        o = c.execute('SELECT * FROM orders WHERE paypal_id = ? AND env = ?', (pid, env())).fetchone()
    if not o:
        raise Refused(404, 'order', 'No such order.')
    if o['state'] in ('paid', 'shipped', 'pending'):
        return done(o, o['state'])
    if o['state'] != 'created':
        raise Refused(409, 'busy', f"Order {o['id']} is already being handled.")
    if missing(config()):
        raise Refused(503, 'closed', 'The shop has just closed. Nothing was charged.')
    # what the buyer approved at PayPal must be what was ordered here
    pp = PP.call('GET', f'/v2/checkout/orders/{pid}')
    unit = pp['purchase_units'][0]
    if cents(unit['amount']['value']) != o['total'] or unit['amount']['currency_code'] != o['currency']:
        raise Refused(409, 'amount', 'The amount at PayPal does not match the order. Nothing was charged.')
    if unit.get('shipping', {}).get('address', {}).get('country_code') != o['country']:
        raise Refused(409, 'country', 'The delivery address is in another country than the one chosen in the cart. Nothing was charged.')
    with db() as c:
        if c.execute("UPDATE orders SET state = 'capturing', updated = ? WHERE id = ? AND state = 'created'",
                     (time.time(), o['id'])).rowcount != 1:
            raise Refused(409, 'busy', f"Order {o['id']} is already being handled.")
        for item, qty in json.loads(o['items'])['uses'].items():
            if c.execute('UPDATE stock SET qty = qty - ? WHERE item = ? AND qty >= ?', (qty, item, qty)).rowcount != 1:
                raise Refused(409, 'stock', 'Somebody just bought the last one. Nothing was charged.')     # all of it rolls back
    try:
        pp = PP.call('POST', f'/v2/checkout/orders/{pid}/capture', {}, request_id=f"{o['id']}-{secrets.token_hex(4)}")
    except PayPalError as e:
        if e.status == 0 or e.issue == 'ORDER_ALREADY_CAPTURED':
            print(f"{o['id']}: capture outcome unknown ({e}); asking PayPal again later", file=sys.stderr, flush=True)
            return {'order': o['id'], 'state': 'pending'}          # follow_up() finds out
        release(o, 'created' if e.issue == 'INSTRUMENT_DECLINED' else 'failed')
        if e.issue == 'INSTRUMENT_DECLINED':
            raise Refused(402, 'retry', 'The card was declined. Choose another way to pay.') from None
        print(f"{o['id']}: capture refused ({e})", file=sys.stderr, flush=True)
        raise Refused(402, 'declined', 'PayPal did not take the payment. Nothing was charged.') from None
    return done(o, settle(o, pp))


def follow_up():
    """Payments left open (no answer, or PayPal is still reviewing them): ask PayPal how they ended"""
    with db() as c:
        rows = c.execute("SELECT * FROM orders WHERE env = ? AND (state = 'pending' OR (state = 'capturing' AND updated < ?))",
                         (env(), time.time() - 60)).fetchall()
    for o in rows:
        try:
            pp = PP.call('GET', f"/v2/checkout/orders/{o['paypal_id']}")
        except PayPalError as e:
            if e.status != 404:
                continue
            pp = {}
        if settle(o, pp) == 'capturing' and time.time() - o['updated'] > STUCK:
            release(o, 'failed')


# ---------- HTTP ----------
class Handler(BaseHTTPRequestHandler):
    timeout = 30
    server_version, sys_version = 'shop', ''

    def reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        for k, v in (('Content-Type', 'application/json'), ('Content-Length', str(len(data))), ('Cache-Control', 'no-store')):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def answer(self, f):
        try:
            self.reply(200, f())
        except Refused as e:
            self.reply(e.status, {'error': e.code, 'message': e.text})
        except PayPalError as e:
            print(e, file=sys.stderr, flush=True)
            self.reply(502, {'error': 'paypal', 'message': 'PayPal is not answering. Nothing was charged: try again in a minute.'})
        except Exception as e:                                     # noqa: BLE001  the buyer gets a sentence, the log the reason
            print('error:', repr(e), file=sys.stderr, flush=True)
            self.reply(500, {'error': 'server', 'message': 'Something went wrong on our side.'})

    def do_GET(self):
        if self.path == '/api/shop':
            return self.answer(shop)
        if os.environ.get('SHOP_SITE'):
            return self.page(os.environ['SHOP_SITE'])
        self.reply(404, {'error': 'path', 'message': 'Not found.'})

    def page(self, root):                                          # for trying it out: nginx does this on the real server
        root = os.path.realpath(root)
        f = os.path.realpath(os.path.join(root, self.path.split('?')[0].lstrip('/') or 'index.html'))
        if not f.startswith(root + os.sep) or not os.path.isfile(f):
            return self.reply(404, {'error': 'path', 'message': 'Not found.'})
        with open(f, 'rb') as h:
            data = h.read()
        self.send_response(200)
        self.send_header('Content-Type', mimetypes.guess_type(f)[0] or 'application/octet-stream')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        m = re.match(r'^/api/orders/([^/]+)/capture$', self.path)
        if not m and self.path != '/api/orders':
            return self.reply(404, {'error': 'path', 'message': 'Not found.'})
        try:
            n = int(self.headers.get('Content-Length') or 0)
            if not 0 <= n <= 4096:
                raise ValueError
            body = json.loads(self.rfile.read(n) or b'{}')
            if not isinstance(body, dict) or not (self.headers.get('Content-Type') or '').startswith('application/json'):
                raise ValueError
        except ValueError:
            self.close_connection = True
            return self.reply(400, {'error': 'body', 'message': 'Bad request.'})
        if not m:
            return self.answer(lambda: create(body))
        if not PAYPAL_ID.match(m[1]):
            return self.reply(404, {'error': 'order', 'message': 'No such order.'})
        self.answer(lambda: capture(m[1]))

    def log_message(self, fmt, *args):
        pass                                                       # nginx keeps the access log


def serve():
    def loop():
        while True:
            time.sleep(120)
            try:
                if os.environ.get('PAYPAL_CLIENT_ID'):
                    follow_up()
            except Exception as e:                                 # noqa: BLE001  tried again in two minutes
                print('follow-up:', repr(e), file=sys.stderr, flush=True)
    threading.Thread(target=loop, daemon=True).start()
    s = ThreadingHTTPServer(('127.0.0.1', int(os.environ.get('SHOP_PORT', '8791'))), Handler)
    s.daemon_threads = True
    why = missing(config())
    print('shop', 'closed: ' + '; '.join(why) if why else f'open ({env()})', flush=True)
    s.serve_forever()


def main(a):
    items = sorted({u for i in catalog().values() for u in i['uses']})
    if a == ['serve']:
        serve()
    elif a == ['stock']:
        have = stock()
        for i in items:
            print(f'{i:5} {have.get(i, 0)}')
    elif len(a) == 3 and a[0] == 'stock' and a[1] in items and a[2].isdigit():
        with db() as c:
            c.execute('INSERT INTO stock VALUES (?, ?) ON CONFLICT (item) DO UPDATE SET qty = excluded.qty', (a[1], int(a[2])))
        print(a[1], a[2])
    elif a and a[0] == 'orders' and a[1:] in ([], ['all']):
        with db() as c:
            rows = c.execute('SELECT * FROM orders' + ('' if a[1:] else " WHERE state IN ('paid', 'pending', 'capturing')")
                             + ' ORDER BY created').fetchall()
        for o in rows:
            what = ', '.join(f'{q} x {s}' for s, q in json.loads(o['items'])['items'].items())
            print(time.strftime('%Y-%m-%d %H:%M', time.localtime(o['created'])), o['id'], f"{o['state']:9}",
                  f"{dollars(o['total'])} {o['currency']}", o['country'], what, f"PayPal {o['capture_id'] or o['paypal_id']}",
                  '' if o['env'] == 'live' else 'TEST')
        print(len(rows), 'orders. Address and receipt: look the PayPal number up in PayPal, Activity.')
    elif len(a) == 2 and a[0] in ('shipped', 'restock'):
        with db() as c:
            o = c.execute('SELECT * FROM orders WHERE id = ?', (a[1],)).fetchone()
            if not o or o['state'] not in (('paid',) if a[0] == 'shipped' else ('paid', 'shipped')):
                sys.exit(f"{a[1]}: {'no such order' if not o else 'is ' + o['state']}")
            if a[0] == 'restock':
                give_back(c, o)
            set_state(c, o['id'], 'shipped' if a[0] == 'shipped' else 'returned')
        print(a[1], a[0])
    elif a == ['check']:
        why = missing(config())
        print('\n'.join('missing: ' + w for w in why) or f'the shop can open ({env()})')
        if os.environ.get('PAYPAL_CLIENT_ID') and os.environ.get('PAYPAL_SECRET'):
            try:
                PP.auth()
                print(f'PayPal accepts the credentials ({env()})')
            except PayPalError as e:
                print('PayPal refuses the credentials:', e)
        sys.exit(1 if why else 0)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
