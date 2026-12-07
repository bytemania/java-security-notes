#!/usr/bin/env bash
# Build main.pdf. Use --clean to rebuild from scratch.
set -euo pipefail
cd "$(dirname "$0")"

case "${1:-}" in
  "")      ;;
  --clean) ./clean.sh --all ;;
  *)       echo "usage: $0 [--clean]" >&2; exit 2 ;;
esac

latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error -synctex=1 main.tex
echo "Built: $PWD/main.pdf"
