#!/bin/sh
# Usage: tools/build_all.sh <dir with fetched live pages, e.g. home.html> <sitemap.xml>   (run from repo root)
set -e
S="$1"; SM="$2"
python3 -I tools/build_city_pages.py "$S" rewritten >/dev/null
python3 -I tools/fix_pages.py "$S" rewritten >/dev/null
python3 -I tools/build_hubs.py "$S" rewritten >/dev/null
python3 -I tools/link_pass.py "$S" rewritten "$SM"
