#!/bin/bash
# build.sh <out dir>: the static website for singularityboards.com (hosted on our own server; .github/workflows/pages.yaml
# runs this on every push to main that touches website/ or viewer/ and keeps the result as the run's "website" artifact).
#   - the Mono theme's pages, rendered without a store (preview/render.js with SITE=1): the homepage, a page per
#     product (shown as coming soon), the shop page and the 404 page
#   - the product photos replaced by site/photos/: renders of the boards ordered in November 2026
#   - the 3D board viewer at /viewer/: its page, the boards it shows and the printed cases. The other boards' files in viewer/
#     are not shown and stay out of the site (tools in case/ and scripts/ read them)
# Needs node and liquidjs on NODE_PATH (npm i liquidjs@10.30.0).
set -e
OUT=$(realpath -m "$1"); W=$(cd "$(dirname "$0")/.." && pwd); R=$(cd "$W/.." && pwd)
rm -rf "$OUT"; mkdir -p "$OUT/viewer/car/tex"
SITE=1 node "$W/preview/render.js" "$W/theme" "$OUT"
cp "$W"/site/photos/*.jpg "$OUT/assets/"      # the boards as ordered in November 2026 (photos/README.md)
cp "$W"/site/install/*.jpg "$OUT/assets/"     # pictures of the installation guides (/install/)
cp "$W"/site/pages/*.{png,jpg} "$OUT/assets/"  # pictures of the board design page
( cd "$R" && git ls-files viewer | grep -E '^viewer/(index\.html$|electrical\.(html|js)$|car\.(html|js)$|car_[a-z_]+\.js$|board_(flow|flow_scene|circuit|copper|currents)\.js$|car/|pins\.json$|datasheets\.json$|part_texts\.json$|n(8993|9495|9697|9900|0105)_|case_one-)' | while read -r f; do cp "$f" "$OUT/$f"; done )
echo "site in $OUT: $(find "$OUT" -type f | wc -l) files, $(du -sh "$OUT" | cut -f1)"
