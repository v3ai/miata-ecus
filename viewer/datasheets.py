#!/usr/bin/env python3
"""Write viewer/datasheets.json: the address of each part's data sheet as a plain PDF, by LCSC code.

LCSC's own data sheet page may not be shown inside another page, the PDF behind it may. The viewer shows that PDF in a
window over the board. Run this again after a part changes: python3 viewer/datasheets.py
"""
import concurrent.futures as cf, json, pathlib, re, sys, urllib.request

HERE = pathlib.Path(__file__).parent
# the sheets LCSC does not have, or whose maker does not let another page show them: the same sheet elsewhere.
# None: no copy that can be shown; the viewer's window then links to the maker's own address (SHEETS in index.html)
OWN = {'C164170': 'https://www.farnell.com/datasheets/2157450.pdf',                       # microSD socket 47219-2001, Molex
       'C132227': 'https://www.electrokit.com/upload/quick/d2/2f/9f17_41038377-tds.pdf',  # CAN chip, NXP
       'C132141': 'https://static.chipdip.ru/lib/821/DOC012821173.pdf',                   # coil, Sunlord's MWSA-S series
       'C90152': 'https://xonstorage.z8.web.core.windows.net/pdf/nxp_mpx5700asx_apr22_xonlink.pdf'}   # MAP sensor MPX5700, Freescale Rev 10; ST's own copy may not be shown
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64)'}


def pdf(code):
    """the PDF behind LCSC's data sheet page, checked: it is a PDF and may be shown in another page"""
    try:
        page = urllib.request.urlopen(urllib.request.Request(f'https://www.lcsc.com/datasheet/{code}.pdf', headers=UA), timeout=20).read().decode('utf8', 'replace')
        url = re.search(r'https://datasheet\.lcsc\.com/[^"\' <>\\?]+\.pdf', page)[0]
        r = urllib.request.urlopen(urllib.request.Request(url, headers={**UA, 'Range': 'bytes=0-7'}), timeout=20)
        return url if r.read(5) == b'%PDF-' and not r.headers.get('X-Frame-Options') and 'frame-ancestors' not in (r.headers.get('Content-Security-Policy') or '') else None
    except Exception as e:
        print(code, e, file=sys.stderr)


html = (HERE / 'index.html').read_text()
codes = set(re.findall(r"'(C\d+)'", re.search(r'const CODES = \{.*?\}', html, re.S)[0]))
for f in HERE.glob('n*_parts.json'):
    codes |= {p['lcsc'] for p in json.loads(f.read_text())['parts'] if p.get('lcsc')}
want = {c: OWN.get(c, c) for c in sorted(codes, key=lambda c: int(c[1:]))}
with cf.ThreadPoolExecutor(5) as ex:
    out = dict(zip(want, ex.map(lambda v: v if not v or v.startswith('http') else pdf(v), want.values())))
missing = [c for c, u in out.items() if not u]
(HERE / 'datasheets.json').write_text(json.dumps({c: u for c, u in out.items() if u}, separators=(',', ':')) + '\n')
print(len(out) - len(missing), 'data sheets, without one:', ', '.join(missing) or 'none')
