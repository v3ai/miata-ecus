"""Writes products.csv (Shopify product import: one ECU per model-year range, each as board only at $350 or a complete kit
at $550, as drafts until the boards are proven)
and products.json (the same data, for the theme preview). usage: python3 make_products.py"""
import csv, json, os
here = os.path.dirname(os.path.abspath(__file__))

COMMON = [
    ('Processor', 'STM32F407, running rusEFI'),
    ('Wideband', 'Built-in LSU 4.9 controller'),
    ('MAP sensor', '700 kPa absolute, on the board'),
    ('Outputs', '8 low-side drivers, 7 protected relay and lamp outputs, 4 ignition'),
    ('Tuning', 'Over USB-C, with TunerStudio or the open-source <a href="https://github.com/RallyPat/LibreTune">LibreTune</a> or <a href="https://v3ai.github.io/clibretune/">clibretune</a>'),
]
VARIANTS = [('Board only', '350.00', ''), ('Complete kit', '550.00', '-kit')]   # (Package option, price, SKU suffix)
INCLUDED = ('Done before it ships: rusEFI loaded with your year\'s base tune, the on-board wideband controller programmed, '
            'the board tested on the bench, the add-on header fitted, and on 1989–95 the year settings made. It reads your '
            'car\'s own sensors, so there is nothing to add for air temperature')
YOU_ADD = 'A Bosch LSU 4.9 sensor (it fits the stock front oxygen sensor\'s hole), a lead made up for the board\'s Molex Micro-Fit plug (AEM\'s ready-made harness does not fit), a vacuum hose to the intake manifold, '
KIT_ADDS = ('A Bosch LSU 4.9 sensor with a lead made up for this board, 3 m of 4 mm silicone vacuum hose and a tee, '
            'a 3 m USB cable and case washers. You add ')

# what has been proven so far, said on each product's page: keep it true
RUN = 'A prototype. This board has started and run a 1996–97 car'
NOT_RUN = 'A prototype. Not run in a car yet'
CASE = '. It does not bolt into the stock ECU case'
# the 1996-2005 boards on sale (ordered in November 2026) have the 1989-95 outline: no stock screw meets a hole in them
NO_CASE = ('<p><strong>This board does not bolt into the stock ECU case.</strong> Its outline and screw holes do not match the '
           'case of these years, and drilling the board does not help. You need another enclosure for it.</p>')

YEARS = [
    dict(key='8993', years='1989–93', title='Plug-in ECU 1989–93', chassis='NA · 1.6', connector='Stock 48-pin (2 plugs)',
         fits='1989–93 MX-5 Miata, manual and manual-swapped (1993 California cars: write to us first)', status='Prototype', tested=NOT_RUN,
         extra='<p>The 1989–93 manual cars have a throttle switch rather than a throttle position sensor. For closed-loop idle, '
               'add a 0–5 V sensor on the stock plug: two 0 Ω links on the board.</p>'
               '<p><strong>1993 California cars</strong> have one wire per injector and need the board set up for that: write to us '
               'before you order.</p>'),
    dict(key='9495', years='1994–95', title='Plug-in ECU 1994–95', chassis='NA · 1.8', connector='Stock 48-pin (2 plugs)',
         fits='1994–95 MX-5 Miata, manual and manual-swapped', status='Prototype', tested=NOT_RUN, extra=''),
    dict(key='9697', years='1996–97', title='Plug-in ECU 1996–97', chassis='NA · 1.8 OBD-II', connector='Stock 76-pin',
         fits='1996–97 MX-5 Miata, manual and manual-swapped', status='Prototype', tested=RUN + CASE, extra=NO_CASE, case=False),
    dict(key='9900', years='1999–2000', title='Plug-in ECU 1999–2000', chassis='NB · 1.8', connector='Stock 64-pin',
         fits='1999–2000 MX-5 Miata, manual and manual-swapped', status='Prototype', tested=NOT_RUN + CASE, extra=NO_CASE, case=False),
    dict(key='0105', years='2001–05', title='Plug-in ECU 2001–05', chassis='NB · 1.8 VVT', connector='Stock 72-pin (3 rows)',
         fits='2001–05 MX-5 Miata, manual and manual-swapped. Not the 2004–05 Mazdaspeed', status='Prototype', tested=NOT_RUN + CASE,
         extra=NO_CASE + '<p><strong>2003–05 cars without an immobiliser:</strong> Mazda\'s diagrams run the fuel pump relay from another wire '
                         '(cavity 2O), which this board does not drive. Check your car\'s plug, or write to us, before you order.</p>', case=False),
]


def table(rows):
    return '<table>' + ''.join(f'<tr><th>{a}</th><td>{b}</td></tr>' for a, b in rows) + '</table>'


def ecu_body(y):
    stock = y.get('case', True)
    it = ('It fits the stock ECU case, with four small openings to cut for the plugs and hose, and plugs' if stock else 'It plugs')
    own = 'your stock ECU case' if stock else 'an enclosure (the board does not bolt into the stock ECU case)'
    return (f'<p>A rusEFI engine computer for the {y["years"]} Mazda MX-5 Miata ({y["chassis"]}). {it} '
            f'into the stock harness connector. Two boards: the universal daughterboard that runs the '
            f'engine, and a motherboard made for your model year.</p>'
            + y['extra']
            + table([('Fits', y['fits']), ('Tested', y['tested']), ('Connector', y['connector'])] + COMMON
                    + [('Included', INCLUDED), ('Board only: you add', YOU_ADD + own), ('Complete kit adds', KIT_ADDS + own)]))


products = []
for y in YEARS:
    products.append(dict(handle=f'plug-in-ecu-{y["years"].replace("–", "-")}', title=y['title'], type='Plug-in ECU',
                         tags=f'ECU, {y["chassis"].split(" · ")[0]}, {y["years"]}',
                         body=ecu_body(y), key=y['key'],
                         image=f'render-assembly-{y["key"]}', status=y['status'],
                         # sku and uses: for the website's own checkout (website/shop/): what one unit takes out of the stock
                         variants=[dict(title=t, price=pr, sku=f'plug-in-ecu-{y["years"].replace("–", "-")}{s}',
                                        uses=[y['key']] + (['kit'] if s else [])) for t, pr, s in VARIANTS]))

HEAD = ['Handle', 'Title', 'Body (HTML)', 'Vendor', 'Type', 'Tags', 'Published', 'Option1 Name', 'Option1 Value',
        'Variant SKU', 'Variant Inventory Policy', 'Variant Fulfillment Service', 'Variant Price',
        'Variant Requires Shipping', 'Variant Taxable', 'Image Src', 'Image Alt Text', 'Gift Card', 'SEO Title',
        'SEO Description', 'Status']
with open(os.path.join(here, 'products.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(HEAD)
    for p in products:
        for i, (opt, price, sku) in enumerate(VARIANTS):
            if i == 0:
                w.writerow([p['handle'], p['title'], p['body'], '', p['type'], p['tags'], 'FALSE', 'Package', opt,
                            p['handle'] + sku, 'deny', 'manual', price, 'TRUE', 'TRUE', '', '', 'FALSE', p['title'],
                            f'{p["title"]}: a plug-in rusEFI engine computer for the Mazda MX-5 Miata.', 'draft'])
            else:   # further variants: handle plus the variant columns only (Shopify's import format)
                w.writerow([p['handle'], '', '', '', '', '', '', '', opt, p['handle'] + sku, 'deny', 'manual', price,
                            'TRUE', 'TRUE', '', '', '', '', '', ''])
json.dump(products, open(os.path.join(here, 'products.json'), 'w'), indent=1, ensure_ascii=False)
print(len(products), 'products')
