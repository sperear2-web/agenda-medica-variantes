"""Extrae del CHANGELOG.md la sección de una versión para usarla como notas del release.

Uso:  python scripts/notas_release.py 1.0.0 [ruta/CHANGELOG.md]
Sale con código 1 si la versión no está documentada (el release no debe publicarse sin notas).
"""

import re
import sys
from pathlib import Path


def extraer_seccion(texto: str, version: str) -> str | None:
    # Desde "## [version]" hasta la siguiente sección o hasta las referencias de enlaces.
    patron = re.compile(
        rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|^\[[^\]]+\]:|\Z)", re.M | re.S
    )
    coincidencia = patron.search(texto)
    return coincidencia.group(1).strip() if coincidencia else None


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    version = argv[1].removeprefix("v")
    raiz = Path(__file__).resolve().parent.parent
    ruta = Path(argv[2]) if len(argv) > 2 else raiz / "CHANGELOG.md"
    seccion = extraer_seccion(ruta.read_text(encoding="utf-8"), version)
    if not seccion:
        print(f"La versión {version} no está documentada en {ruta}", file=sys.stderr)
        return 1
    sys.stdout.reconfigure(encoding="utf-8")
    print(seccion)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
