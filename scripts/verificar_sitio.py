"""Verifica el sitio estático generado: todo enlace interno (href/src) debe existir como archivo.

Se ejecuta en CI después del build, antes de publicar el artefacto. Sale con código 1 si hay
enlaces rotos.

Uso:  python scripts/verificar_sitio.py [_site] [--base /mi-repo]
"""

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

ENLACE = re.compile(r'(?:href|src)="([^"]+)"')


def archivo_para(url_path: str, sitio: Path, base: str) -> Path | None:
    """Traduce una ruta absoluta del sitio publicado a un archivo dentro de `sitio`."""
    if base and not url_path.startswith(base + "/"):
        return None
    relativo = unquote(url_path[len(base) :].lstrip("/"))
    destino = sitio / relativo
    return destino / "index.html" if url_path.endswith("/") or destino.is_dir() else destino


def verificar(sitio: Path, base: str) -> list[tuple[str, str]]:
    rotos = []
    for pagina in sitio.rglob("*.html"):
        ruta_pagina = "/" + pagina.relative_to(sitio).as_posix()
        url_pagina = base + ruta_pagina
        for ref in ENLACE.findall(pagina.read_text(encoding="utf-8")):
            u = urlparse(ref)
            if u.scheme or u.netloc or ref.startswith(("#", "mailto:")):
                continue  # externo o ancla
            absoluto = urljoin(url_pagina, u.path)
            destino = archivo_para(absoluto, sitio, base)
            if destino is None or not destino.is_file():
                rotos.append((ruta_pagina, ref))
    return rotos


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sitio", nargs="?", default="_site")
    parser.add_argument("--base", default="", help="BASE_PATH con el que se construyó el sitio")
    args = parser.parse_args(argv)
    sitio, base = Path(args.sitio), args.base.rstrip("/")
    paginas = list(sitio.rglob("*.html"))
    if not paginas:
        print(f"No hay páginas en {sitio}", file=sys.stderr)
        return 1
    rotos = verificar(sitio, base)
    print(f"Páginas revisadas: {len(paginas)} · enlaces rotos: {len(rotos)}")
    for pagina, ref in rotos:
        print(f"  ROTO  {pagina}  ->  {ref}")
    return 1 if rotos else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
