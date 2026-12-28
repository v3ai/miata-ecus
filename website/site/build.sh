#!/bin/bash
# build.sh <out dir>: the static website for singularityboards.com (hosted on our own server; .github/workflows/pages.yaml
# runs this on every push to main that touches website/ or viewer/ and keeps the result as the run's "website" artifact).
#   - the Mono theme's pages, rendered without a store (preview/render.js with SITE=1): the homepage, a page per
#     product (shown as coming soon), the shop page and the 404 page
#   - the product photos replaced by site/photos/: renders of the boards ordered in November 2026
#   - the 3D board viewer at /viewer/ (viewer/index.html and its assets as committed)
# Needs node and liquidjs on NODE_PATH (npm i liquidjs@10.30.0).
set -e
OUT=$(realpath -m "$1"); W=$(cd "$(dirname "$0")/.." && pwd); R=$(cd "$W/.." && pwd)
rm -rf "$OUT"; mkdir -p "$OUT/viewer"
SITE=1 node "$W/preview/render.js" "$W/theme" "$OUT"
cp "$W"/site/photos/*.jpg "$OUT/assets/"      # the boards as ordered in November 2026 (photos/README.md)
cp "$W"/site/install/*.jpg "$OUT/assets/"     # pictures of the installation guides (/install/)
cp "$W"/site/pages/*.{png,jpg} "$OUT/assets/"  # pictures of the board design page
( cd "$R" && git ls-files viewer | grep -vE '\.(py|sh)$' | while read -r f; do cp "$f" "$OUT/$f"; done )
echo "site in $OUT: $(find "$OUT" -type f | wc -l) files, $(du -sh "$OUT" | cut -f1)"
