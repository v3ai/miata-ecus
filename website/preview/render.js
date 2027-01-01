/* Static preview of the Mono Shopify theme without a store: renders the theme's real Liquid with liquidjs, plus small
   stand-ins for Shopify's own tags, filters and objects, against made-up store data (products from
   ../products/products.json). Not what Shopify serves byte for byte, but the same templates, sections and CSS.
   usage: node render.js <theme dir> <out dir>      (needs liquidjs: npm i liquidjs)
   SITE=1: the static website instead (singularityboards.com, scripts in website/site/): a page per product, and the email
   sign-ups and the store's Contact / Shipping / Returns / Privacy pages replaced by links to the project on GitHub.
   "open" in website/shop/shop.json decides whether it sells: false, no cart, no prices and every board shown as a prototype; true, Buy now
   buttons and the terms page: through PayPal Payment Links (payment_links), or without those the cart and website/shop/. */
'use strict';
const fs = require('fs');
const path = require('path');
const { Liquid, Tag, Value } = require('liquidjs');

const THEME = path.resolve(process.argv[2]);
const OUT = path.resolve(process.argv[3]);
const PRODUCTS = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'products', 'products.json'), 'utf8'));
const SITE = process.env.SITE === '1';
const SHOP = JSON.parse(fs.readFileSync(process.env.SHOP_CONFIG || path.join(__dirname, '..', 'shop', 'shop.json'), 'utf8'));
const SELLS = SITE && SHOP.open === true;
// payment_links: the Buy now button opens the PayPal Payment Link of the chosen package: {"ecu": link, "kit": link} per board,
// or one link for both, where the buyer chooses again at PayPal (null = sold out). Without them, the site's own cart.
const PROTO = SITE && !SELLS;      // nothing for sale: the boards are shown as prototypes
const LINKS = SELLS && SHOP.payment_links;
const CART = SELLS && !LINKS;
const SHIPS = SHOP.ships_text || `within ${SHOP.ships_within_days} days`;
if (SELLS) for (const k of ['contact_email', 'ships_within_days', 'returns_days'])
  if (SHOP[k] == null) throw new Error(`shop.json: the shop is open but ${k} is not set`);
if (SELLS && (!Object.keys(SHOP.shipping).length || Object.values(SHOP.shipping).some((v) => v == null)))
  throw new Error('shop.json: the shop is open but shipping has no price');
const STORE_NAME = process.env.STORE_NAME || (SITE ? 'Singularity Boards' : 'Store Name');
const REPO = 'https://github.com/v3ai/miata-ecus';
const OURS = SITE && SHOP.contact_email && require('../site/pages/pages.js');      // About and board design pages
const read = (p) => fs.readFileSync(path.join(THEME, p), 'utf8');
const locale = JSON.parse(read('locales/en.default.json'));
const schemaOf = (src) => { const m = src.match(/\{%-?\s*schema\s*-?%\}([\s\S]*?)\{%-?\s*endschema\s*-?%\}/); return m ? JSON.parse(m[1]) : {}; };

const engine = new Liquid({ root: [path.join(THEME, 'snippets')], extname: '.liquid', jsTruthy: false, strictVariables: false, strictFilters: true });

/* ---------- tags ---------- */
function swallow(name, end) {
  engine.registerTag(name, class extends Tag {
    constructor(token, remain, liquid) { super(token, remain, liquid); while (remain.length) { const t = remain.shift(); if (t.name === end) return; } throw new Error(`no ${end}`); }
    * render() { return ''; }
  });
}
swallow('schema', 'endschema');
swallow('doc', 'enddoc');
swallow('javascript', 'endjavascript');
function wrapper(name, end, open, close, scope) {
  engine.registerTag(name, class extends Tag {
    constructor(token, remain, liquid) {
      super(token, remain, liquid);
      this.args = token.args; this.tpls = [];
      const stream = this.liquid.parser.parseStream(remain)
        .on(`tag:${end}`, () => stream.stop())
        .on('template', (tpl) => this.tpls.push(tpl))
        .on('end', () => { throw new Error(`${name} not closed`); });
      stream.start();
    }
    * render(ctx, emitter) {
      const extra = scope ? yield* scope(this, ctx) : {};
      emitter.write(typeof open === 'function' ? yield* open(this, ctx) : open);
      ctx.push(extra);
      yield this.liquid.renderer.renderTemplates(this.tpls, ctx, emitter);
      ctx.pop();
      emitter.write(close);
    }
  });
}
wrapper('style', 'endstyle', '<style>', '</style>');
const FORM_ACTIONS = { product: '/cart/add', customer: '/contact#footer', contact: '/contact', storefront_password: '/password' };
wrapper('form', 'endform', function* (tag, ctx) {
  const type = tag.args.match(/^\s*'([^']+)'/)[1];
  let attrs = '';
  for (const m of tag.args.matchAll(/([\w-]+):\s*('[^']*'|[\w.]+)/g)) {
    const v = m[2].startsWith("'") ? m[2].slice(1, -1) : yield new Value(m[2], tag.liquid).value(ctx, false);
    attrs += ` ${m[1]}="${v}"`;
  }
  return `<form method="post" action="${FORM_ACTIONS[type] || '#'}" accept-charset="UTF-8"${attrs}>`;
}, '</form>', function* () { return { form: { errors: null, 'posted_successfully?': false } }; });
wrapper('paginate', 'endpaginate', '', '', function* () { return { paginate: { pages: 1, parts: [], current_page: 1 } }; });

engine.registerTag('layout', class extends Tag { * render() { return ''; } });
engine.registerTag('section', class extends Tag {
  constructor(token, remain, liquid) { super(token, remain, liquid); this.name = token.args.match(/'([^']+)'/)[1]; }
  * render(ctx, emitter) { emitter.write(yield renderSection(this.name, {}, this.name, ctx.getAll())); }
});
engine.registerTag('sections', class extends Tag {
  constructor(token, remain, liquid) { super(token, remain, liquid); this.name = token.args.match(/'([^']+)'/)[1]; }
  * render(ctx, emitter) {
    const group = JSON.parse(read(`sections/${this.name}.json`));
    let html = '';
    for (const id of group.order) html += yield renderSection(group.sections[id].type, group.sections[id], id, ctx.getAll());
    emitter.write(html);
  }
});

/* ---------- filters ---------- */
const lookup = (key) => key.split('.').reduce((o, k) => (o == null ? o : o[k]), locale);
engine.registerFilter('t', function (key, ...args) {
  const opts = {}; for (const a of args) if (Array.isArray(a)) opts[a[0]] = a[1];
  let s = lookup(key);
  if (s && typeof s === 'object') s = opts.count === 1 ? s.one : s.other;
  if (s == null) return `[missing: ${key}]`;
  return String(s).replace(/\{\{\s*(\w+)\s*\}\}/g, (_, k) => (opts[k] ?? ''));
});
const kw = (args) => { const o = {}; for (const a of args) if (Array.isArray(a)) o[a[0]] = a[1]; return o; };
const money = (c) => (c == null ? '$—' : '$' + (c / 100).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ','));
engine.registerFilter('money', money);
engine.registerFilter('money_with_currency', (c) => (c == null ? '$—' : money(c) + ' USD'));
engine.registerFilter('money_without_currency', (c) => (c == null ? '' : (c / 100).toFixed(2)));
engine.registerFilter('asset_url', (n) => `assets/${n}`);
engine.registerFilter('shopify_asset_url', (n) => `#${n}`);
engine.registerFilter('stylesheet_tag', (u) => `<link rel="stylesheet" href="${u}">`);
engine.registerFilter('image_url', (img) => (img && img.src) || img || '');
engine.registerFilter('image_tag', (src, ...args) => {
  const o = kw(args);
  return `<img src="${src}" alt="${o.alt ?? ''}" width="2000" height="1300"${o.loading ? ` loading="${o.loading}"` : ''}${o.sizes ? ` sizes="${o.sizes}"` : ''}${o.class ? ` class="${o.class}"` : ''}>`;
});
engine.registerFilter('placeholder_svg_tag', (_, cls) => `<svg class="${cls || ''}" viewBox="0 0 525 525" xmlns="http://www.w3.org/2000/svg"><rect x="160" y="160" width="205" height="205"/></svg>`);
engine.registerFilter('font_face', () => '');
engine.registerFilter('font_modify', (f) => f);
engine.registerFilter('handle', (s) => String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''));
engine.registerFilter('default_errors', () => '');
engine.registerFilter('payment_button', () => '');
engine.registerFilter('media_tag', (m) => (m && m.external_id ? `<div class="product__video"><a class="video-frame video-frame--short" href="https://www.youtube.com/shorts/${m.external_id}" target="_blank" rel="noopener" data-video-id="${m.external_id}" aria-label="Play the video: ${m.alt}">
<img src="https://i.ytimg.com/vi/${m.external_id}/oardefault.jpg" alt="" loading="lazy" decoding="async"><span class="video-frame__play" aria-hidden="true"></span></a></div><figcaption>${m.caption}</figcaption>` : ''));
engine.registerFilter('time_tag', (d) => String(d));
engine.registerFilter('format_address', () => '');
engine.registerFilter('format_code', (s) => s);
engine.registerFilter('link_to', (t, u) => `<a href="${u}">${t}</a>`);

/* ---------- store data ---------- */
const settingsSchema = JSON.parse(read('config/settings_schema.json'));
const settings = { ...JSON.parse(read('config/settings_data.json')).current };
for (const g of settingsSchema) for (const s of g.settings || []) if (s.id && settings[s.id] === undefined && s.default !== undefined) settings[s.id] = s.default;
settings.type_heading_font = { family: 'Jost', fallback_families: 'sans-serif', weight: 700 };
settings.type_body_font = { family: 'Jost', fallback_families: 'sans-serif', weight: 400 };

const PAGES = { home: 'index.html', product: 'product.html', cart: SITE && !CART ? 'index.html#shop' : 'cart.html', collection: 'collection.html' };
// Variants from products.json (Package: Board only / Complete kit); a product without them gets one default variant
function variantsOf(p, i) {
  const vs = (p.variants && p.variants.length ? p.variants : [{ title: 'Default Title', price: '399.00' }])
    .map((v, k) => ({ id: 1000 + 10 * i + k, title: v.title, sku: v.sku, price: Math.round(parseFloat(v.price) * 100), available: true, options: [v.title] }));
  const only = vs.length === 1 && vs[0].title === 'Default Title';
  const prices = vs.map((v) => v.price);
  return {
    price: Math.min(...prices), compare_at_price: null, price_varies: new Set(prices).size > 1, available: true,
    has_only_default_variant: only,
    options_with_values: only ? [] : [{ name: 'Package', position: 1, values: vs.map((v) => v.title), selected_value: vs[0].title }],
    variants: vs,
  };
}
const VIDEO_ID = JSON.parse(read('templates/index.json')).sections.video.settings.youtube_id;      // the first run, also on the homepage
// the shop is closed. A board's text without what comes with an order, and a page without prices and the order form
const prototypeText = (body) => body.replace(/<tr><th>(Included|Board only: you add|Complete kit adds)<\/th>[\s\S]*?<\/tr>/g, '')
  .replace(/Check your car's plug, or write to us, before you order\./, 'Check your car\'s plug first.')
  .replace(/ and need the board set up for that: write to us before you order\./, ' and need the board set up for that.').replace(' (1993 California cars: write to us first)', ' (1993 California cars need a change on the board)');
const NOT_SOLD = '<div class="product__note rte"><p><strong>Prototype, not for sale.</strong> This board is from our first test run. The boards for sale will be a later version.</p></div>';
const prototypePage = (html) => html.replace(/<form[^>]*data-product-form[\s\S]*?<\/form>/, NOT_SOLD)
  .replace(/<div class="product__price" data-price-wrap[\s\S]*?<\/div>/, '').replace(/<span class="price" data-price>[\s\S]*?<\/span>/g, '')
  .replace(/(<span class="card__badge status">)Coming soon/g, '$1Prototype').replace(/<meta property="og:price:[^>]*>\s*/g, '')
  .replace(/<script type="application\/json" data-product-json>[\s\S]*?<\/script>/, '');
const years = (p) => p.handle.replace('plug-in-ecu-', '').replace('-', '–');
const firstRun = (p) => ({ media_type: 'external_video', external_id: VIDEO_ID, alt: 'the first start',
  caption: p.key === '9697' ? 'The first start: this board running a 1996–97 car.' : `The first start: the 1996–97 board, running a 1996–97 car. The ${years(p)} board has not been run in a car yet.` });
const products = PRODUCTS.map((p, i) => {
  const img = { src: `assets/${p.image}-1200.jpg`, alt: p.title, media_type: 'image' };
  return {
    id: i + 1, key: p.key, title: p.title, handle: p.handle, url: SITE ? `products/${p.handle}.html` : PAGES.product, type: p.type, description: PROTO ? prototypeText(p.body) : p.body,
    tags: p.tags.split(', ').concat(PROTO ? ['coming-soon'] : []),
    featured_media: img, media: [img, SITE ? firstRun(p) : { src: 'assets/render-assembly-lifted-1200.jpg', alt: 'Exploded', media_type: 'image' }],
    ...variantsOf(p, i),
  };
});
// the shop is closed: every product and variant unavailable, so the theme shows its badge ("Prototype", see prototypePage)
if (PROTO) for (const p of products) { p.available = false; for (const v of p.variants) v.available = false; }
products.forEach((p) => { p.selected_or_first_available_variant = p.variants[0]; });
const collection = { title: PROTO ? 'The boards' : 'Shop', url: PAGES.collection, products, products_count: products.length, description: '' };
const menus = {
  'main-menu': { links: [[PROTO ? 'Boards' : 'Shop', `${PAGES.home}#shop`], ['How it works', `${PAGES.home}#how`], ['FAQ', `${PAGES.home}#faq`], ...(OURS ? [['Install', 'install/'], ['Board design', 'design.html'], ['About', 'about.html']] : [])] },
  footer: { links: SITE
    ? [...(SELLS ? [['Shipping and returns', 'policies.html']] : []), ...(SHOP.contact_email ? [['Contact', `mailto:${SHOP.contact_email}`]] : []), ['Source on GitHub', REPO], ['Install guide', SHOP.contact_email ? 'install/' : `${REPO}/blob/main/INSTALL.md`], ['Build guide', `${REPO}/blob/main/BUILD.md`], ['3D viewer', 'viewer/']]
    : [['Contact', '#'], ['Shipping', '#'], ['Returns', '#'], ['Privacy', '#']] },
};
// website: the texts that point at the store's email sign-up point at the project instead
const SITE_TEXT = {
  announcement: SELLS ? 'Boards are on sale' : 'Prototypes: not for sale',
  ship: SELLS ? `<p>${SHIPS[0].toUpperCase() + SHIPS.slice(1)} of your order. See <a href="policies.html">shipping and returns</a>.</p>` : '<p>No. The boards we have made so far are prototypes: we test on them and do not sell them. The boards for sale will be a later version, once it is built and tested. Follow the project on GitHub for news.</p>',
};
// the shop is closed: the homepage's texts that speak of a price or a sale
const PROTO_TEXT = [
  ['The most affordable\nMiata ECU', 'A plug-in\nMiata ECU'],
  [/<p>\$350\. (A rusEFI engine computer[^<]*built in\.) No other[^<]*<\/p>/, '<p>$1 The boards shown here are prototypes and are not for sale.</p>'],
  ['From $350', 'Prototype'], [/^When does it ship\?$/, 'Can I buy one?'], [/^Shop$/, 'The boards'],
  ['so it is sold for off-road', 'so it is for off-road'], ['Sold for off-road and competition use only.', 'For off-road and competition use only.'],
  ['so it is not for sale: the boards in the shop are the two-board version', 'so it is not for sale either: the prototypes on this site are the two-board version'],
];
const proto = (v) => (typeof v === 'string' ? PROTO_TEXT.reduce((t, [a, b]) => t.replace(a, b), v) : v);
// the boards shown are the prototypes ordered in November 2026: their module plugs onto sockets
const ORDERED = [[/one processor module, soldered flat onto a motherboard/, 'one processor module, plugged onto a motherboard']];
const days = (n) => `${n} day${n === 1 ? '' : 's'}`;
const region = new Intl.DisplayNames(['en'], { type: 'region' });
const policies = () => `<div class="page-width shop-cart"><header class="collection-head"><h1 class="h1">Shipping and returns</h1></header><div class="rte">
<h2>What you are buying</h2><p>A prototype, from the first run of a new design. Each product's page says what has been tested on that board and what has not. For off-road and competition use only: it replaces an emissions-certified engine computer and is not legal on public roads.</p>
<h2>Shipping</h2><p>Your order ships ${SHIPS}. The sensor, hose and cable of a complete kit may come in a separate package. If we cannot manage that, we write to you, and you can cancel for a full refund.</p>
<table><tr><th>Ships to</th><th>Per order</th></tr>${Object.entries(SHOP.shipping).map(([c, v]) => `<tr><td>${region.of(c)}</td><td>${money(Math.round(parseFloat(v) * 100))}</td></tr>`).join('')}</table>
<h2>Returns</h2><p>${SHOP.returns_days > 0 ? `You can return it within ${days(SHOP.returns_days)} of delivery. Write to us first. The refund goes back through PayPal.` : 'We do not take returns of a board that works as described. If yours arrives damaged or does not work, write to us.'} ${SHOP.returns_note || ''}</p>
<h2>Paying, and your details</h2><p>PayPal takes the payment, by PayPal account or card. We never see your card. PayPal gives us your name, email and delivery address, and we use them only for your order.${CART ? " This website keeps the order number, what was bought and PayPal's reference, and your browser keeps the cart." : ' This website stores nothing about you.'}${LINKS ? ' Sales tax, where it applies, is added on PayPal\'s page.' : ''}</p>
<h2>Contact</h2><p>${SHOP.seller}, <a href="mailto:${SHOP.contact_email}">${SHOP.contact_email}</a></p></div></div>`;
// one link for both packages: both prices and one button, the package is chosen on PayPal's page. A link each: a package
// selector with one Buy now button per package, and the choice decides which of them shows (CSS only, base.css)
const linkBox = (p) => {
  const links = LINKS[p.key], own = links && typeof links === 'object';
  const ship = Object.entries(SHOP.shipping).map(([c, v]) => `${money(Math.round(parseFloat(v) * 100)).replace('.00', '')} shipping, ${region.of(c)} only`).join('; ');
  const more = `${ship}. Ships ${SHIPS}. <a href="policies.html">Shipping and returns</a></p>
<p style="margin:0"><a href="#install">How to install it</a></p>`;
  if (!own) return `<ul class="product__facts">${p.variants.map((v) => `<li><span>${v.title}</span><span>${money(v.price)}</span></li>`).join('')}</ul>
<div class="buy-row buy-row--link">${links ? `<a class="btn btn--full" data-add-button href="${links}">Buy now</a>` : '<button class="btn btn--full" data-add-button disabled>Sold out</button>'}</div>
<p class="muted" style="margin:0">You choose the package and pay on PayPal's page, by PayPal account or card. ${more}`;
  const pk = p.variants.map((v) => ({ id: v.sku.endsWith('-kit') ? 'kit' : 'ecu', title: v.title, price: money(v.price).replace('.00', '') })).map((v) => ({ ...v, url: links[v.id] }));
  const first = pk.find((v) => v.url) || pk[0];
  return `<div class="package"><fieldset class="package__options"><legend class="label">Choose</legend>${pk.map((v) =>
    `<label><input type="radio" name="package" value="${v.id}" autocomplete="off"${v === first ? ' checked' : ''}><span>${v.title}</span><span>${v.url ? v.price : 'Sold out'}</span></label>`).join('')}</fieldset>
<div class="buy-row buy-row--link">${pk.map((v) => (v.url ? `<a class="btn btn--full" data-add-button data-package="${v.id}" href="${v.url}">Buy now · ${v.price}</a>`
    : `<button class="btn btn--full" data-add-button data-package="${v.id}" disabled>Sold out</button>`)).join('')}</div></div>
<p class="muted" style="margin:0">You pay on PayPal's page, by PayPal account or card. ${more}`;
};
const linkList = (h) => ({ links: (menus[h] || { links: [] }).links.map(([title, url]) => ({ title, url, active: false })) });

function resolveSettings(schemaSettings, given) {
  const out = {};
  for (const s of schemaSettings || []) {
    if (!s.id) continue;
    let v = given && given[s.id] !== undefined ? given[s.id] : s.default;
    if (s.type === 'link_list') v = linkList(v);
    if (s.type === 'collection') v = v ? collection : null;
    if (s.type === 'product') v = v ? products[0] : null;
    if (s.type === 'image_picker') v = v || null;
    if (v === undefined) v = null;
    out[s.id] = v;
  }
  return out;
}

async function renderSection(type, data, id, scope) {
  if (SITE && id === 'cta') return '';   // the email sign-up block: the website has no sign-up
  const src = read(`sections/${type}.liquid`);
  if (SITE) {
    data = JSON.parse(JSON.stringify(data || {}));
    data.settings = data.settings || {};
    if (type === 'footer') data.settings.show_newsletter = false;
    if (data.settings.announcement) data.settings.announcement = SITE_TEXT.announcement;
    if (type === 'hero' && SELLS) data.settings.button_label = 'Buy now';
    if (PROTO) for (const o of [data, ...Object.values(data.blocks || {})]) for (const k in o.settings || {}) o.settings[k] = proto(o.settings[k]);
    if (type === 'hero' && PROTO) data.settings.button_label = 'See the boards';
    if (data.settings.text) for (const [a, b] of ORDERED) data.settings.text = data.settings.text.replace(a, b);
    for (const b of Object.values(data.blocks || {}))
      if (b.settings && /sign up below/i.test(b.settings.answer || '')) b.settings.answer = SITE_TEXT.ship;
  }
  const schema = schemaOf(src);
  const settingsIn = { ...(data.settings || {}) };
  if (type === 'featured-collection' && !settingsIn.collection) settingsIn.collection = 'preview';
  const blocks = (data.block_order || []).map((bid) => {
    const b = data.blocks[bid];
    const bs = (schema.blocks || []).find((x) => x.type === b.type) || {};
    return { id: bid, type: b.type, settings: resolveSettings(bs.settings, b.settings), shopify_attributes: '' };
  });
  const section = { id, settings: resolveSettings(schema.settings, settingsIn), blocks };
  const globals = { ...scope }; delete globals.section;
  const html = await engine.parseAndRender(src, { ...scope, section }, { globals });
  const tag = schema.tag || 'div';
  return `<${tag} id="shopify-section-${id}" class="shopify-section ${schema.class || ''}">${html}</${tag}>`;
}

async function page(file, template, scopeExtra, overrides) {
  const scope = {
    shop: { name: STORE_NAME, money_format: '${{amount}}', customer_accounts_enabled: false, description: '' },
    settings, cart: { item_count: 1, items: [], total_price: null, currency: { iso_code: 'USD' } },
    routes: { root_url: PAGES.home, cart_url: PAGES.cart, search_url: '#', account_url: '#', all_products_collection_url: PAGES.collection },
    request: { locale: { iso_code: 'en' }, page_type: template, origin: '' }, template: { name: template },
    canonical_url: '', page_title: STORE_NAME, content_for_header: '', powered_by_link: SITE ? '' : '<a href="https://www.shopify.com">Powered by Shopify</a>',
    current_page: 1, ...scopeExtra,
  };
  const raw = scopeExtra && scopeExtra.raw_body;        // the website's own pages (cart, terms) have no theme template
  const tpl = raw ? { order: [] } : JSON.parse(read(`templates/${template}.json`));
  let body = raw || '';
  for (const id of tpl.order) {
    const data = JSON.parse(JSON.stringify(tpl.sections[id]));
    if (overrides && overrides[id]) Object.assign(data.settings, overrides[id]);
    body += await renderSection(data.type, data, id, scope);
    if (OURS && template === 'index' && id === 'shop') body += OURS.panel();
  }
  body += (scopeExtra && scopeExtra.after_body) || '';
  let html = await engine.parseAndRender(read(`layout/${tpl.layout || 'theme'}.liquid`), { ...scope, content_for_layout: body }, { globals: scope });
  // the preview loads Jost from Google Fonts in place of Shopify's font CDN
  html = html.replace('</head>', '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jost:ital,wght@0,400;0,700;1,400&display=swap"></head>');
  if (scope.page_image_file) html = html.replace('</head>', `<meta property="og:image" content="https://singularityboards.com/assets/${scope.page_image_file}"></head>`);
  if (OURS) html = html.replace(SITE_TEXT.announcement, () => `${SITE_TEXT.announcement} <span aria-hidden="true">·</span> <a href="design.html" style="text-decoration:underline;white-space:nowrap">${OURS.bar}</a>`);
  if (LINKS && scope.product) {
    html = html.replace(/<form[^>]*data-product-form[\s\S]*?<\/form>/, () => linkBox(scope.product))
      .replace(/<div class="product__price" data-price-wrap[\s\S]*?<\/div>/, '');
  }
  if (PROTO) html = prototypePage(html);
  if (SITE) {
    if (!CART) html = html.replace(/<a href="[^"]*" id="cart-link">[\s\S]*?<\/a>/, '');   // no cart
    if (CART) html = html.replace('</head>', '<script src="assets/shop.js" defer="defer"></script></head>');
    html = html.replace(/\s*<link rel="preconnect" href="https:\/\/fonts\.shopifycdn\.com"[^>]*>/, '');
    // pages in products/ reach the rest with ../; the 404 page is served at any depth, so it uses root links
    const pre = file === '404.html' ? '/' : '../'.repeat(file.split('/').length - 1);
    if (pre) html = html.replace(/(href|src)="(?![a-z]+:|\/|#)([^"]*)"/g, (m, a, u) => `${a}="${pre}${u}"`);
  }
  fs.mkdirSync(path.dirname(path.join(OUT, file)), { recursive: true });
  fs.writeFileSync(path.join(OUT, file), html);
  console.log('wrote', file, html.length);
}

(async () => {
  fs.mkdirSync(path.join(OUT, 'assets'), { recursive: true });
  for (const f of fs.readdirSync(path.join(THEME, 'assets'))) fs.copyFileSync(path.join(THEME, 'assets', f), path.join(OUT, 'assets', f));
  await page(PAGES.home, 'index', {});
  if (SITE) {
    const install = require('../site/install/guide.js'), mail = SHOP.contact_email;     // the installation guides, for the boards shown
    const player = (read('sections/video.liquid').match(/<style>[\s\S]*<\/script>/) || [''])[0];      // click to play, as on the homepage
    for (const p of products) {
      const y = mail && install.YEARS.find((x) => x.board === p.key);
      await page(p.url, 'product', { product: p, page_title: p.title, after_body: player + (y ? install.section(y, mail) : '') });
    }
    await page(PAGES.collection, 'collection', { collection, page_title: collection.title });
    await page('404.html', '404', { page_title: 'Not found' });
    if (mail) {
      await page('install/index.html', 'page', { raw_body: install.index(mail), page_title: 'Installation' });
      for (const y of install.YEARS) await page(`install/${y.id}.html`, 'page', { raw_body: install.page(y, mail), page_title: `Install the ${y.years} board` });
    }
    if (OURS) {
      await page('design.html', 'page', { raw_body: OURS.design(mail, SHOP.design_link), page_title: 'Custom circuit board design', page_description: OURS.DESIGN, page_image_file: 'design-layout-1200.png' });
      await page('about.html', 'page', { raw_body: OURS.about(mail, PROTO), page_title: 'About us', page_description: OURS.ABOUT, page_image_file: 'photo-board-1996-97.jpg' });
    }
    if (SELLS) await page('policies.html', 'page', { raw_body: policies(), page_title: 'Shipping and returns' });
    if (CART) {
      fs.copyFileSync(path.join(__dirname, '..', 'site', 'shop.js'), path.join(OUT, 'assets', 'shop.js'));
      await page('cart.html', 'cart', { raw_body: fs.readFileSync(path.join(__dirname, '..', 'site', 'cart.html'), 'utf8'), page_title: 'Cart' });
    }
    return;
  }
  const product = products[0];
  await page(PAGES.product, 'product', { product, page_title: product.title });
  await page(PAGES.collection, 'collection', { collection, page_title: 'Shop' });
  const item = { url: PAGES.product, image: product.featured_media, product, variant: product.variants[0], properties: [], final_price: product.variants[0].price,
    final_line_price: product.variants[0].price, quantity: 1, key: 'k1', url_to_remove: '#', line_level_discount_allocations: [] };
  await page(PAGES.cart, 'cart', { cart: { item_count: 1, items: [item], total_price: product.variants[0].price, cart_level_discount_applications: [], currency: { iso_code: 'USD' } }, page_title: 'Cart' });
})().catch((e) => { console.error(e); process.exit(1); });
