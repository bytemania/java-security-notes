#!/usr/bin/env bash
# Remove generated files. Keeps the books (PDF, EPUB, MOBI) unless --all is given.
set -euo pipefail
cd "$(dirname "$0")"

case "${1:-}" in
  ""|--all) ;;
  *) echo "usage: $0 [--all]" >&2; exit 2 ;;
esac

exts=(aux log out toc lof lot lol fls fdb_latexmk synctex.gz 'synctex(busy)'
      acn acr alg glo gls glg glsdefs ist xdy idx ind ilg bbl bcf blg run.xml)
for ext in "${exts[@]}"; do
  find . -path ./.git -prune -o -type f -name "*.$ext" -exec rm -f {} +
done
find . -path ./.git -prune -o -type d -name '_minted*' -prune -exec rm -rf {} +
rm -rf _ebook

if [[ "${1:-}" == "--all" ]]; then
  rm -f main.pdf main.epub main.mobi
fi
echo "Clean."
