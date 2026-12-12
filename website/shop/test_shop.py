"""The checkout service against a stand-in for PayPal.   python3 website/shop/test_shop.py"""
import importlib.util
import json
import os
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
T = tempfile.mkdtemp()
cfg = dict(open=True, currency='USD', contact_email='a@example.com', seller='Test', ships_within_days=10, shipping={'US': '12.50', 'CA': '30'},
           returns_days=14, returns_note='', max_per_order=4)
os.environ.update(SHOP_CONFIG=T + '/shop.json', SHOP_DB=T + '/db', PAYPAL_CLIENT_ID='id', PAYPAL_SECRET='secret', PAYPAL_ENV='sandbox')
spec = importlib.util.spec_from_file_location('server', os.path.join(HERE, 'server.py'))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)


class Fake(BaseHTTPRequestHandler):
    """The few PayPal calls the service makes. `mode` says how the next captures end."""
    orders, mode, captures, country = {}, 'COMPLETED', 0, 'US'

    def send(self, status, body):
        d = json.dumps(body).encode()
        self.send_response(status)
        self.send_header('Content-Length', str(len(d)))
        self.end_headers()
        self.wfile.write(d)

    def do_GET(self):
        o = Fake.orders.get(self.path.split('/')[-1])
        self.send(200, o) if o else self.send(404, {'name': 'RESOURCE_NOT_FOUND'})

    def do_POST(self):
        body = self.rfile.read(int(self.headers['Content-Length']))
        if self.path == '/v1/oauth2/token':
            return self.send(200, {'access_token': 't', 'expires_in': 3000})
        if self.path == '/v2/checkout/orders':
            o = json.loads(body)
            u = o['purchase_units'][0]
            b = u['amount']['breakdown']
            lines = sum(S.cents(i['unit_amount']['value']) * int(i['quantity']) for i in u['items'])
            assert lines == S.cents(b['item_total']['value']) and lines + S.cents(b['shipping']['value']) == S.cents(u['amount']['value'])
            o.update(id=f'PAY{len(Fake.orders):05}', status='APPROVED')
            u['shipping'] = {'address': {'country_code': Fake.country}}
            Fake.orders[o['id']] = o
            return self.send(201, o)
        o = Fake.orders[self.path.split('/')[-2]]
        mode = Fake.mode
        if mode in ('INSTRUMENT_DECLINED', 'PAYEE_ACCOUNT_RESTRICTED'):
            return self.send(422, {'name': 'UNPROCESSABLE_ENTITY', 'details': [{'issue': mode}]})
        if mode != 'NOT_DONE':
            Fake.captures += 1
            o['purchase_units'][0]['payments'] = {'captures': [{'id': 'CAP' + o['id'], 'status': 'COMPLETED' if mode == 'LOST' else mode}]}
        if mode in ('LOST', 'NOT_DONE'):
            return self.send(503, {})
        self.send(201, o)

    def log_message(self, *a):
        pass


def start(handler):
    s = ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return f'http://127.0.0.1:{s.server_port}'


os.environ['PAYPAL_API'] = start(Fake)
URL = start(S.Handler)
K96, B96 = 'plug-in-ecu-1996-97-kit', 'plug-in-ecu-1996-97'


def call(path, body=None, kind='application/json'):
    data = None if body is None else body if isinstance(body, bytes) else json.dumps(body).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(URL + path, data=data, headers={'Content-Type': kind})) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


class Shop(unittest.TestCase):
    def setUp(self):
        with open(T + '/shop.json', 'w') as f:
            json.dump(cfg, f)
        if os.path.exists(T + '/db'):
            os.remove(T + '/db')
        S.main(['stock', '9697', '3'])
        S.main(['stock', 'kit', '1'])
        Fake.mode, Fake.captures, Fake.country = 'COMPLETED', 0, 'US'

    def order(self, items=None, country='US'):
        s, b = call('/api/orders', {'items': items or {B96: 1}, 'country': country})
        self.assertEqual(s, 200, b)
        return b

    def pay(self, o):
        return call(f"/api/orders/{o['id']}/capture", {})

    def state(self, o):
        with S.db() as c:
            return c.execute('SELECT state FROM orders WHERE id = ?', (o['order'],)).fetchone()[0]

    def test_shop_page(self):
        s, b = call('/api/shop')
        self.assertTrue(b['open'] and b['test'])
        self.assertEqual((b['items'][B96]['price'], b['items'][B96]['left'], b['items'][K96]['left']), (35000, 3, 1))
        self.assertEqual(b['items']['plug-in-ecu-2001-05']['left'], 0)
        self.assertNotIn('secret', json.dumps(b))

    def test_closed(self):
        for k, v in (('open', False), ('contact_email', None), ('shipping', {'US': None}), ('returns_days', None),
                     ('payment_links', {'9697': 'https://example.com'})):
            with open(T + '/shop.json', 'w') as f:
                json.dump(dict(cfg, **{k: v}), f)
            self.assertEqual(call('/api/shop')[1], {'open': False})
            self.assertEqual(call('/api/orders', {'items': {B96: 1}, 'country': 'US'})[0], 503)

    def test_sale(self):
        o = self.order({B96: 1, K96: 1})
        self.assertEqual(Fake.orders[o['id']]['purchase_units'][0]['amount']['value'], '862.50')
        self.assertEqual(S.stock(), {'9697': 3, 'kit': 1})               # nothing is set aside until the buyer approves
        self.assertEqual(self.pay(o), (200, {'order': o['order'], 'state': 'paid'}))
        self.assertEqual(S.stock(), {'9697': 1, 'kit': 0})
        self.assertEqual(self.pay(o)[1]['state'], 'paid')                # a second click does not pay twice
        self.assertEqual((Fake.captures, S.stock()['9697']), (1, 1))
        S.main(['shipped', o['order']])
        self.assertEqual(self.state(o), 'shipped')
        S.main(['restock', o['order']])
        self.assertEqual(S.stock(), {'9697': 3, 'kit': 1})

    def test_bad_carts(self):
        for items in ({}, {'x': 1}, {B96: 0}, {B96: -1}, {B96: 1.5}, {B96: True}, {B96: '1'}, {B96: 5}, [B96], None):
            self.assertEqual(call('/api/orders', {'items': items, 'country': 'US'})[0], 400, items)
        self.assertEqual(call('/api/orders', {'items': {B96: 1}, 'country': 'FR'})[0], 400)
        self.assertEqual(call('/api/orders', {'items': {B96: 4}, 'country': 'US'})[0], 409)
        self.assertEqual(call('/api/orders', {'items': {K96: 2}, 'country': 'US'})[0], 409)
        self.assertEqual(call('/api/orders', b'x' * 5000)[0], 400)
        self.assertEqual(call('/api/orders', b'[]')[0], 400)
        self.assertEqual(call('/api/orders', b'{"items": {}}', 'text/plain')[0], 400)
        self.assertEqual(call('/api/orders/PAY99999/capture', {})[0], 404)
        self.assertEqual(call('/api/orders/..%2f/capture', {})[0], 404)
        self.assertEqual(call('/shop.json')[0], 404)

    def test_changed_amount_or_country(self):
        o = self.order()
        Fake.orders[o['id']]['purchase_units'][0]['amount']['value'] = '1.00'
        self.assertEqual((self.pay(o)[1]['error'], Fake.captures), ('amount', 0))
        Fake.country = 'CA'
        self.assertEqual((self.pay(self.order())[1]['error'], Fake.captures), ('country', 0))
        self.assertEqual(self.pay(self.order(country='CA'))[1]['state'], 'paid')

    def test_last_one(self):
        S.main(['stock', '9697', '1'])
        orders = [self.order() for _ in range(6)]
        out = []
        ts = [threading.Thread(target=lambda o=o: out.append(self.pay(o)[0])) for o in orders]
        [t.start() for t in ts], [t.join() for t in ts]
        self.assertEqual(sorted(out), [200] + [409] * 5)
        self.assertEqual((Fake.captures, S.stock()['9697']), (1, 0))

    def test_same_order_at_once(self):
        o, out = self.order(), []
        ts = [threading.Thread(target=lambda: out.append(self.pay(o)[0])) for _ in range(5)]
        [t.start() for t in ts], [t.join() for t in ts]
        self.assertEqual((Fake.captures, S.stock()['9697']), (1, 2))

    def test_declined(self):
        o, Fake.mode = self.order(), 'INSTRUMENT_DECLINED'
        self.assertEqual((self.pay(o)[1]['error'], S.stock()['9697']), ('retry', 3))
        Fake.mode = 'COMPLETED'
        self.assertEqual(self.pay(o)[1]['state'], 'paid')                 # with another card
        o, Fake.mode = self.order(), 'PAYEE_ACCOUNT_RESTRICTED'
        self.assertEqual((self.pay(o)[1]['error'], self.state(o), S.stock()['9697']), ('declined', 'failed', 2))
        o, Fake.mode = self.order(), 'DECLINED'
        self.assertEqual((self.pay(o)[1]['error'], self.state(o), S.stock()['9697']), ('declined', 'failed', 2))

    def test_pending(self):
        o, Fake.mode = self.order(), 'PENDING'
        self.assertEqual((self.pay(o)[1]['state'], S.stock()['9697']), ('pending', 2))
        S.follow_up()
        self.assertEqual(self.state(o), 'pending')
        Fake.orders[o['id']]['purchase_units'][0]['payments']['captures'][0]['status'] = 'COMPLETED'
        S.follow_up()
        self.assertEqual((self.state(o), S.stock()['9697']), ('paid', 2))

    def age(self, s):
        with S.db() as c:
            c.execute('UPDATE orders SET updated = ?', (time.time() - s,))

    def test_lost_answer(self):
        o, Fake.mode = self.order(), 'LOST'                               # PayPal took the money, its answer never came
        self.assertEqual((self.pay(o)[1]['state'], S.stock()['9697']), ('pending', 2))
        self.age(90)
        S.follow_up()
        self.assertEqual((self.state(o), S.stock()['9697']), ('paid', 2))
        o, Fake.mode = self.order(), 'NOT_DONE'                           # no answer and no payment
        self.pay(o)
        self.age(90)
        S.follow_up()
        self.assertEqual((self.state(o), S.stock()['9697']), ('capturing', 1))
        self.age(S.STUCK + 60)
        S.follow_up()
        self.assertEqual((self.state(o), S.stock()['9697']), ('failed', 2))


if __name__ == '__main__':
    unittest.main()
