#!/usr/bin/env bash
# Genera la demo estática de solo lectura con django-distill, una carpeta por variante:
#
#   _site/index.html     portada que enlaza a las variantes
#   _site/basica/        APP_VARIANT=basica
#   _site/premium/       APP_VARIANT=premium
#
# Variables:
#   SECRET_KEY  obligatoria (en CI se genera una efímera)
#   BASE_PATH   ruta donde se publicará el sitio, p. ej. "/mi-repo" en GitHub Pages ("" = raíz)
#   SALIDA      carpeta de salida (por defecto _site)
# Uso:  bash scripts/build_site.sh [variante ...]     (por defecto: basica premium)
set -euo pipefail

: "${SECRET_KEY:?Defina SECRET_KEY antes de construir el sitio}"
BASE="${BASE_PATH:-}"
BASE="${BASE#/}"
BASE="${BASE%/}"
SALIDA="${SALIDA:-_site}"
VARIANTES=("$@")
[ ${#VARIANTES[@]} -eq 0 ] && VARIANTES=(basica premium)

rm -rf "$SALIDA" _build
mkdir -p "$SALIDA" _build

for V in "${VARIANTES[@]}"; do
  PREFIJO="${BASE:+$BASE/}$V"
  echo "::group::Exportando variante '$V' en /$PREFIJO/"
  export APP_VARIANT="$V" URL_PREFIX="$PREFIJO" STATIC_EXPORT=1 DEBUG=False
  export DATABASE_URL="sqlite:///_build/$V.sqlite3"
  python manage.py migrate --noinput -v 0
  python manage.py seed_demo --reset
  python manage.py distill generate --output-directory "_build/$V" --collectstatic --force --quiet
  mv "_build/$V/$PREFIJO" "$SALIDA/$V"
  echo "Páginas generadas: $(find "$SALIDA/$V" -name '*.html' | wc -l)"
  echo "::endgroup::"
done

# Portada generada desde config/features.json, con enlaces relativos a cada variante.
VERSION="$(git describe --tags --always 2>/dev/null || echo 'local')"
python scripts/portada.py --version "$VERSION" "${VARIANTES[@]}" > "$SALIDA/index.html"
touch "$SALIDA/.nojekyll"   # GitHub Pages: servir los archivos tal cual (sin Jekyll)
rm -rf _build

echo "Sitio generado en $SALIDA/ (base: /${BASE})"
