#!/usr/bin/env bash
# Builds main.epub and main.mobi from the LaTeX sources. Run ./build.sh first.
# Needs pandoc and calibre (ebook-convert), and checks the EPUB with epubcheck if
# it is installed. With --prepare or --convert it does only the first or second half.
set -euo pipefail
cd "$(dirname "$0")"

case "${1:-}" in
  ""|--prepare|--convert) ;;
  *) echo "usage: $0 [--prepare|--convert]" >&2; exit 2 ;;
esac

# First half: needs LaTeX, Ghostscript, and Python 3 with Pygments
if [ "${1:-}" != --convert ]; then
  python3 ebook/prepare.py
fi
[ "${1:-}" = --prepare ] && exit 0

# Second half: needs neither LaTeX nor Python
pandoc _ebook/book.tex --from=latex --to=epub3 --output=main.epub \
  --metadata-file=_ebook/metadata.yaml --lua-filter=ebook/filter.lua \
  --resource-path=_ebook --css=ebook/style.css --css=_ebook/highlight.css \
  --epub-cover-image=_ebook/cover.png --syntax-highlighting=none \
  --toc --toc-depth=2 --split-level=2 --fail-if-warnings
if command -v epubcheck >/dev/null; then
  epubcheck --quiet main.epub
fi
ebook-convert main.epub main.mobi --mobi-file-type=both > _ebook/calibre.log \
  || { tail -40 _ebook/calibre.log; exit 1; }
echo "Built: $PWD/main.epub and $PWD/main.mobi"
