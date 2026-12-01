"""Genera la portada (index.html) del sitio estático a partir de config/features.json.

La lista de características de cada variante NO se escribe a mano: se lee del modelo de
características, que es la única fuente de verdad.

Uso:  python scripts/portada.py [--version vX.Y.Z] [variante ...] > _site/index.html
"""

import argparse
import json
import sys
from datetime import UTC, datetime
from html import escape
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
COLORES = {"basica": "#0b6e99", "premium": "#6b3fa0"}

PLANTILLA = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{producto} · Demo de variantes</title>
  <style>
    body {{ margin: 0; font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      background: #f6f7f9; color: #1f2933; line-height: 1.5; }}
    main {{ max-width: 860px; margin: 3rem auto; padding: 0 1rem; }}
    .sub {{ color: #616e7c; margin-top: 0; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 1rem; margin: 2rem 0; }}
    .card {{ background: #fff; border: 1px solid #d9dee5; border-radius: 10px; padding: 1.25rem;
      text-decoration: none; color: inherit; border-top: 6px solid var(--c); }}
    .card:hover {{ box-shadow: 0 4px 14px rgba(0,0,0,.08); }}
    .card h2 {{ margin: 0 0 .5rem; color: var(--c); }}
    ul {{ padding-left: 1.2rem; margin: .5rem 0 0; }}
    .no {{ color: #9aa5b1; text-decoration: line-through; }}
    .tipo {{ font-size: .75rem; color: #616e7c; }}
    .nota {{ background: #fff4e5; border: 1px solid #f5d9b0; border-radius: 8px;
      padding: .75rem 1rem; color: #8a4b00; }}
    footer {{ color: #616e7c; font-size: .85rem; margin-top: 2rem; }}
  </style>
</head>
<body>
<main>
  <h1>{producto}</h1>
  <p class="sub">Una sola base de código y {n} variantes del producto, seleccionadas con
    <code>APP_VARIANT</code>.</p>
  <div class="grid">
{tarjetas}
  </div>
  <p class="nota">Demo estática de solo lectura, generada y publicada automáticamente por el
    pipeline CI/CD cuando todas las pruebas pasan. El inicio de sesión, agendar y cancelar
    citas se demuestran ejecutando el proyecto en local.</p>
  <footer>Versión <strong>{version}</strong> · generado el {fecha} ·
    UNEMI · Gestión de la Configuración de Software</footer>
</main>
</body>
</html>
"""


def tarjeta(clave: str, modelo: dict) -> str:
    variante = modelo["variantes"][clave]
    items = []
    for c in modelo["caracteristicas"].values():
        activa = c["variantes"].get(clave, False)
        clase = "" if activa else ' class="no"'
        items.append(
            f'<li{clase}>{escape(c["nombre"])} <span class="tipo">({escape(c["tipo"])})</span></li>'
        )
    return (
        f'    <a class="card" style="--c:{COLORES.get(clave, "#3e4c59")}" href="{clave}/">\n'
        f"      <h2>{escape(variante['nombre'])}</h2>\n"
        f"      <p>{escape(variante.get('descripcion', ''))}</p>\n"
        f"      <ul>{''.join(items)}</ul>\n"
        f"    </a>"
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variantes", nargs="*")
    parser.add_argument("--version", default="local")
    args = parser.parse_args(argv)

    modelo = json.loads((RAIZ / "config" / "features.json").read_text(encoding="utf-8"))
    claves = args.variantes or list(modelo["variantes"])
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write(
        PLANTILLA.format(
            producto=escape(modelo.get("producto", "Agenda Médica")),
            n=len(claves),
            tarjetas="\n".join(tarjeta(c, modelo) for c in claves),
            version=escape(args.version),
            fecha=datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC"),
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
