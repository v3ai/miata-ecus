/* The website's own cart and checkout: the cart lives in this browser (localStorage), prices and stock come from
   /api/shop, PayPal's buttons take the payment (website/shop/server.py is the other end). Loaded after theme.js. */
(function () {
  'use strict';
  var base = new URL('..', document.currentScript.src).href;      // the site's root: this file is in assets/
  var KEY = 'sb-cart';
  var $ = function (sel, el) { return (el || document).querySelector(sel); };
  var money = function (c) { return '$' + (c / 100).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ','); };

  function load() {
    try { var c = JSON.parse(localStorage.getItem(KEY)); return c && typeof c === 'object' && !Array.isArray(c) ? c : {}; } catch (e) { return {}; }
  }
  function save(cart) {
    try { localStorage.setItem(KEY, JSON.stringify(cart)); } catch (e) { /* private window: the cart lasts as long as the page */ }
    count(cart);
  }
  function total(cart) { return Object.keys(cart).reduce(function (n, k) { return n + cart[k]; }, 0); }
  function count(cart) {
    document.querySelectorAll('[data-cart-count]').forEach(function (el) { el.textContent = total(cart); el.hidden = total(cart) === 0; });
  }
  function api(path, body) {
    return fetch('/api/' + path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {})
      .then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (b) {
          if (!r.ok) { var e = new Error(b.message || 'The checkout is not answering. Try again in a minute.'); e.code = b.error; throw e; }
          return b;
        });
      });
  }
  var cart = load();
  count(cart);
  var ready = api('shop').catch(function () { return { open: false }; });

  /* ---------- product page ---------- */
  var section = $('[data-product-section]');
  if (section) {
    var form = $('form[data-product-form]', section), button = $('[data-add-button]', form);
    var product = JSON.parse($('[data-product-json]', section).textContent);
    var say = $('[data-form-error]', form), info = null;
    var sku = function () {
      var id = $('[data-variant-select]', form).value;
      return product.variants.filter(function (v) { return String(v.id) === id; })[0].sku;
    };
    var show = function () {
      if (!info) return;
      var item = info.open && info.items[sku()], left = item ? item.left : 0;
      button.disabled = left < 1;
      button.textContent = !info.open ? 'Not on sale right now' : left < 1 ? 'Sold out' : 'Buy now';
    };
    button.disabled = true;
    ready.then(function (s) { info = s; show(); });
    form.addEventListener('change', show);        // after theme.js has put the chosen version in the select
    window.addEventListener('submit', function (e) {
      if (e.target !== form) return;
      e.preventDefault(); e.stopPropagation();    // theme.js would post to a store's cart
      if (button.disabled) return;
      var qty = Math.max(1, parseInt($('input[name="quantity"]', form).value, 10) || 1), s = sku(), next = load();
      var want = (next[s] || 0) + qty;
      var rest = info.max - (total(next) - (next[s] || 0));
      var most = Math.min(info.items[s].left, rest);
      if (want > most) {
        say.textContent = most > (next[s] || 0) || most < 1 && !next[s] ? 'Only ' + Math.max(0, most - (next[s] || 0)) + ' more can go in the cart.' : 'Your cart already has as many as it can take.';
        say.hidden = false;
        if (next[s]) return void setTimeout(function () { location.href = base + 'cart.html'; }, 1500);
        return;
      }
      next[s] = want; save(next);
      location.href = base + 'cart.html';
    }, true);
  }

  /* ---------- cart page ---------- */
  var page = $('[data-shop-cart]');
  if (!page) return;
  var views = page.querySelectorAll('[data-view]');
  var view = function (name) { views.forEach(function (v) { v.hidden = v.getAttribute('data-view') !== name; }); };
  var error = $('[data-error]', page), agree = $('[data-agree]', page), country = $('[data-country]', page), box = $('[data-paypal]', page);
  var fail = function (text) { error.textContent = text || ''; error.hidden = !text; };

  ready.then(function (shop) {
    if (!shop.open) return view(total(cart) ? 'closed' : 'empty');
    $('[data-test]', page).hidden = !shop.test;
    // what the shop no longer sells, or has fewer of, comes out of an old cart
    Object.keys(cart).forEach(function (s) {
      var left = shop.items[s] ? shop.items[s].left : 0;
      var n = Math.min(Math.floor(Number(cart[s])) || 0, left);
      if (n !== cart[s]) fail('Your cart changed: we have fewer left than it asked for.');
      if (n > 0) cart[s] = n; else delete cart[s];
    });
    save(cart);
    var names = typeof Intl.DisplayNames === 'function' ? new Intl.DisplayNames(['en'], { type: 'region' }) : { of: function (c) { return c; } };
    Object.keys(shop.shipping).forEach(function (c) { country.add(new Option(names.of(c), c)); });

    function draw() {
      if (!total(cart)) return view('empty');
      view('cart');
      var list = $('[data-items]', page), goods = 0;
      list.textContent = '';
      Object.keys(cart).forEach(function (s) {
        var it = shop.items[s], li = document.createElement('li');
        goods += it.price * cart[s];
        li.className = 'cart-item';
        li.innerHTML = '<a class="cart-item__media" tabindex="-1" aria-hidden="true"><img alt=""></a><div class="cart-item__details"><a class="h4"></a><span class="price"></span></div>' +
          '<div class="cart-item__end"><div class="qty"><button type="button" aria-label="Decrease quantity">&minus;</button><input type="number" aria-label="Quantity" readonly><button type="button" aria-label="Increase quantity">+</button></div>' +
          '<span class="price"></span><button type="button" class="remove-link">Remove</button></div>';
        li.querySelectorAll('a').forEach(function (a) { a.href = 'products/' + it.page + '.html'; });
        $('img', li).src = 'assets/' + it.image + '-1200.jpg';
        $('.h4', li).textContent = it.title;
        var prices = li.querySelectorAll('.price'); prices[0].textContent = money(it.price); prices[1].textContent = money(it.price * cart[s]);
        var b = li.querySelectorAll('button'); $('input', li).value = cart[s];
        b[1].disabled = cart[s] >= it.left || total(cart) >= shop.max;
        var change = function (n) { if (n > 0) cart[s] = n; else delete cart[s]; fail(''); save(cart); draw(); };
        b[0].onclick = function () { change(cart[s] - 1); }; b[1].onclick = function () { change(cart[s] + 1); }; b[2].onclick = function () { change(0); };
        list.appendChild(li);
      });
      var ship = shop.shipping[country.value];
      $('[data-goods]', page).textContent = money(goods);
      $('[data-shipping]', page).textContent = money(ship);
      $('[data-total]', page).textContent = money(goods + ship) + ' ' + shop.currency;
    }
    country.onchange = function () { fail(''); draw(); };
    draw();

    var loaded = false;
    agree.checked = false;
    agree.onchange = function () { box.hidden = !agree.checked; if (agree.checked && !loaded) { loaded = true; buttons(); } };

    function finish(r) {
      cart = {}; save(cart); view('done');
      $('[data-title]', page).textContent = 'Thank you';
      $('[data-done-text]', page).textContent = r.state === 'paid'
        ? 'Your order is paid. PayPal has emailed you a receipt.'
        : 'PayPal is still processing the payment. It will email you when it is done: please do not pay a second time.';
      $('[data-done-order]', page).textContent = r.order;
      var a = $('[data-contact]', page); a.href = 'mailto:' + shop.contact; a.textContent = shop.contact;
      window.scrollTo(0, 0);
    }

    function buttons() {
      var s = document.createElement('script');
      s.src = 'https://www.paypal.com/sdk/js?client-id=' + encodeURIComponent(shop.client_id) + '&currency=' + shop.currency + '&intent=capture&components=buttons';
      s.onerror = function () { loaded = false; agree.checked = false; box.hidden = true; s.remove(); fail('PayPal did not load. Check your connection or ad blocker, then tick the box again.'); };
      s.onload = function () {
        var told = false, where;
        window.paypal.Buttons({
          style: { color: 'black', shape: 'rect', label: 'pay' },
          createOrder: function () {
            fail(''); told = false; where = country.value;
            return api('orders', { items: cart, country: where }).then(function (o) { return o.id; })
              .catch(function (e) { told = true; fail(e.message); throw e; });
          },
          onShippingAddressChange: function (data, actions) {
            if (data.shippingAddress && data.shippingAddress.countryCode !== where) return actions.reject(data.errors && data.errors.COUNTRY_ERROR);
          },
          onApprove: function (data, actions) {
            return api('orders/' + data.orderID + '/capture', {}).then(finish, function (e) {
              told = true;
              // no clear answer: the payment may have gone through
              fail(!e.code || e.code === 'server' ? 'We lost the connection while PayPal was taking the payment. Check your PayPal account before you pay again, or write to ' + shop.contact + '.' : e.message);
              if (e.code === 'retry') return actions.restart();
            });
          },
          onError: function () { if (!told) fail('PayPal reported a problem. If you are not sure whether you paid, check your PayPal account before trying again.'); }
        }).render(box);
      };
      document.head.appendChild(s);
    }
  });
})();
