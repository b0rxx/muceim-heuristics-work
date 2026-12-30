#!/usr/bin/env bash
# Zip de entrega de Borja: el informe y el código. Uso: ./make_zip.sh [salida.zip]
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
out="${1:-entrega_borja.zip}"
rm -f "$out"
{
  git ls-files --cached --others --exclude-standard   # sin .venv, data/ ni cachés
  find presentations/ao-uflp-iov -type f              # ignorada por git, pero va en la entrega
} | grep -vE '(^|/)(report|figures|feedbacks|__pycache__|\.ruff_cache)/|\.(tex|sty|pdf|zip|pyc)$|(^|/)(todo|TODO|AGENTS|exercises|notes)\.md$|(^|/)(\.DS_Store|\.gitignore|pyrightconfig\.json)$|^(README\.md|make_zip\.sh)$' \
  | sort -u | zip -q "$out" -@
zip -q "$out" informe_borja.pdf
unzip -tq "$out"
du -h "$out"
