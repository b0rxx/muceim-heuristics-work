#!/usr/bin/env bash
# Zip de entrega del equipo: el informe conjunto y el código. Uso: ./make_zip.sh [salida.zip]
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
out="${1:-entrega_borja_erik.zip}"
rm -f "$out"
# git ls-files deja fuera .venv, data/ y cachés
git ls-files --cached --others --exclude-standard \
  | grep -vE '(^|/)(report|figures|feedbacks)/|\.(tex|sty|pdf|zip)$|(^|/)(todo|TODO|AGENTS|exercises|notes)\.md$|(^|/)(\.gitignore|pyrightconfig\.json)$|^(README\.md|make_zip\.sh)$' \
  | sort -u | zip -q "$out" -@
zip -q "$out" informe_borja_erik.pdf
unzip -tq "$out"
du -h "$out"
