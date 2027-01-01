# Selling on singularityboards.com

**The shop is closed (2026-12-31).** The boards ordered in November 2026 are prototypes and are not sold to others. `"open"` is `false` and the boards' links are
taken out of [shop.json](shop.json), so the website shows boards without prices, as in development: the combined ones, which have not been built yet. The board design service (`"design_link"`) still sells: it does not depend on `"open"`.

- **The old links work without the site:** switch the five boards' links off in PayPal too (Pay & Get Paid, Payment Links and Buttons). Keep the board design link.
- **To open it again** with boards that are for sale: put their new links in `"payment_links"`, set `"open": true`, and go through the product texts and installation guides,
  which all say that the boards have not been built.

The rest of this page is how it works when it is open.

**The shop sells through PayPal Payment Links** (used from 2026-12-12 to 2026-12-31): each product page's *Buy now* button opens that board's page at
PayPal, where the buyer picks the package and pays. The links, shipping price and terms are in [shop.json](shop.json).

| To | Do |
|---|---|
| Change stock or a price | In PayPal: Pay & Get Paid, Payment Links and Buttons. A price is also in `../products/make_products.py`, shipping also in `shop.json`: change both |
| Mark a board sold out on the site | Set its link to `null` in `shop.json`, push |
| Close the shop | `"open": false` in `shop.json`, push (and switch the links off in PayPal: they work without the site) |
| Sell a [board design](https://singularityboards.com/design.html) by button | Put its PayPal Payment Link in `"design_link"` in `shop.json`, push: both buttons on the page become *Buy it now* and the steps change to paying first. `null` = the buttons open an email |
| See orders | PayPal, Activity |

- **One link per package** opens the exact checkout and turns on the package selector on the product pages: in `payment_links`, `"9697": {"ecu": "<link>", "kit": "<link>"}`. A board with one
  link for both (`"9697": "<link>"`, as now) has no selector, and the buyer picks the package at PayPal: PayPal has no way to choose
  it in the link (tried 2026-12-13).
- **Stock is per package at PayPal:** *Board only* and *Complete kit* each have their own number, and they share the same boards. The
  two numbers together must not be more than the boards there are.
- **Tax:** PayPal charges 4 % on orders to Alabama (its account setting). City and county tax is due only where the business itself is
  present (its own city and county), not at every Alabama address a carrier delivers to: Alabama rule 810-6-5-.04.02.
- **Before shipping a board:** [the list below](#before-you-ship-a-board).

The rest of this page is the website's own cart and checkout, which is **not in use**: it needs a service on the web server. It comes
into play only when `payment_links` is taken out of `shop.json`.

# The website's own checkout (not in use)

The website's own cart and checkout. Buyers pay with a PayPal account or a card, in PayPal's window. It needs
`"open"` true and no `payment_links` in [shop.json](shop.json). While `"open"` is false every board is shown as in development.

| File | What it does |
|---|---|
| `shop.json` | Open or closed, shipping prices by country, contact address, shipping and return times. The site build and the service both read it |
| `server.py` | The service behind `/api/`: creates and captures the PayPal order, keeps stock and the order list. Python only, nothing to install |
| `../site/shop.js`, `../site/cart.html` | Cart and checkout in the browser. The terms page is in `../preview/render.js` |
| `nginx.conf.example`, `singularity-shop.service` | For the web server |
| `test_shop.py` | `python3 website/shop/test_shop.py`: the service against a stand-in for PayPal |

- **Prices and totals are decided on the server** (prices from `../products/make_products.py`), never by the browser. Before taking
  money it checks that the amount and the country at PayPal are the ones ordered.
- **Stock is set aside just before the payment**, so the last board cannot be sold twice. It starts at 0: nothing sells until
  you enter it.
- **If PayPal's answer gets lost,** the service asks again every two minutes until it knows.

## Opening it

A push to `main` publishes the website within minutes, but **not this service**: it is installed on the server once.

1. **PayPal:** a business account, then an app at [developer.paypal.com](https://developer.paypal.com/dashboard/applications).
   It gives a client ID and a secret, one pair for Sandbox (testing) and one for Live.
2. **On the server:** a copy of this repository that is updated with the site (the service file expects `/opt/miata-ecus`). Then
   ```
   sudo install -m 600 /dev/null /etc/singularity-shop.env
   sudoedit /etc/singularity-shop.env        # PAYPAL_CLIENT_ID=...  PAYPAL_SECRET=...  PAYPAL_ENV=sandbox
   sudo useradd --system --no-create-home singularity-shop
   sudo cp website/shop/singularity-shop.service /etc/systemd/system/
   sudo systemctl enable --now singularity-shop
   ```
   and add the two parts of `nginx.conf.example` to nginx. **Never commit the secret.**
3. **Fill in `shop.json`:** contact address, shipping price per country, days to ship, days for returns (0 = none). Read the terms
   page it makes: it is a draft for you to approve.
4. **Enter the stock** (below): only boards that have passed the list in *Before you ship a board*.
5. **Try it with sandbox credentials** on your own computer, with a copy of `shop.json` that has `"open": true`:
   ```
   export SHOP_CONFIG=/path/to/copy.json PAYPAL_CLIENT_ID=... PAYPAL_SECRET=... SHOP_DB=/tmp/shop.sqlite3
   NODE_PATH=.../node_modules bash website/site/build.sh /tmp/site
   python3 website/shop/server.py stock 9697 2
   SHOP_SITE=/tmp/site python3 website/shop/server.py serve      # http://127.0.0.1:8791/
   ```
   Pay with a sandbox buyer account from PayPal's developer page. The cart says *Test mode*.
6. **Go live:** Live credentials and `PAYPAL_ENV=live` in the env file, `sudo systemctl restart singularity-shop`, then `"open": true`
   in `shop.json`, pushed to `main`. Buy one yourself and refund it.

To close it, set `"open": false` and push. To stop sales at once, `sudo systemctl stop singularity-shop`: the pages then say
*Not on sale right now*.

## Day to day

On the server, in `/opt/miata-ecus`, put this in front of each command:
`sudo -u singularity-shop SHOP_DB=/var/lib/singularity-shop/shop.sqlite3 python3 -B website/shop/server.py`

| Command | |
|---|---|
| `stock` | What is left |
| `stock 9697 3` | Three 1996-97 boards to sell (`8993`, `9495`, `9697`, `9900`, `0105`). `stock kit 2`: parts for two complete kits |
| `orders` | Paid and not shipped yet. The buyer's name and address are in PayPal, under the number shown |
| `shipped SB-...` | Takes it off that list |
| `restock SB-...` | After a refund, when the board is back. Refund in PayPal itself |

## Before you ship a board

The boards ordered in November 2026 ([ordered-boards/2026-11](../../ordered-boards/2026-11/ABOUT.md)) are prototypes: **do not ship them to anyone.** The list below was
written for them; go through it again for the boards that are sold. To use a prototype yourself, it needs the rework in [BRING-UP.md](../../ordered-boards/2026-11/BRING-UP.md) first. Above all:

- [ ] **R110 changed to 62 Ω** on every daughterboard. As made, the wideband reads about lambda 1.0 whatever the mixture is.
- [ ] R21 and R22 fitted; air-temperature jumper on STOCK and the car's own sensor curve entered.
- [ ] Flashed, set for the year and run on the bench, as the product page promises.
- [ ] The product page's **Tested** line is still true (`tested` in `../products/make_products.py`). Only the 1996-97 board has run
      in a car, and no 1996-2005 board has been checked in its stock case.

Not handled here: sales tax (prices are charged as listed), and whether you may sell these where the buyer lives. An engine
computer that replaces an emissions-certified one is not legal on public roads in the US.
