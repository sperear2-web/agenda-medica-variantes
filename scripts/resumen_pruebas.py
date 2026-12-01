"""Convierte los reportes JUnit XML y de cobertura en Markdown para $GITHUB_STEP_SUMMARY.

Uso:  python scripts/resumen_pruebas.py reports/junit.xml [reports/coverage.xml] [--titulo T]
"""

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def leer_junit(ruta: Path) -> tuple[dict, list[tuple[str, str]]]:
    raiz = ET.parse(ruta).getroot()
    suites = [raiz] if raiz.tag == "testsuite" else raiz.findall("testsuite")
    totales = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0, "time": 0.0}
    fallidas = []
    for suite in suites:
        for clave in totales:
            totales[clave] += float(suite.get(clave, 0))
        for caso in suite.iter("testcase"):
            problema = caso.find("failure")
            if problema is None:
                problema = caso.find("error")
            if problema is not None:
                nombre = f"{caso.get('classname')}::{caso.get('name')}"
                mensaje = (problema.get("message") or "").splitlines()[0][:160]
                fallidas.append((nombre, mensaje))
    return totales, fallidas


def leer_cobertura(ruta: Path) -> float | None:
    if not ruta.exists():
        return None
    return float(ET.parse(ruta).getroot().get("line-rate", 0)) * 100


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("junit")
    parser.add_argument("cobertura", nargs="?")
    parser.add_argument("--titulo", default="Resultados de pruebas")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")

    junit = Path(args.junit)
    if not junit.exists():
        print(f"### ❌ {args.titulo}\n\nNo se generó el reporte de pruebas ({junit}).")
        return 0
    t, fallidas = leer_junit(junit)
    fallos = int(t["failures"] + t["errors"])
    pasaron = int(t["tests"] - fallos - t["skipped"])
    icono = "✅" if fallos == 0 else "❌"
    print(f"### {icono} {args.titulo}\n")
    print("| Total | Pasaron | Fallaron | Omitidas | Duración |")
    print("|------:|--------:|---------:|---------:|---------:|")
    print(f"| {int(t['tests'])} | {pasaron} | {fallos} | {int(t['skipped'])} | {t['time']:.1f} s |")
    cobertura = leer_cobertura(Path(args.cobertura)) if args.cobertura else None
    if cobertura is not None:
        print(f"\n**Cobertura de líneas:** {cobertura:.1f} %")
    if fallidas:
        print(
            "\n**Pruebas fallidas** (ver el paso *Ejecutar pruebas* del job para el traceback):\n"
        )
        for nombre, mensaje in fallidas:
            print(f"- `{nombre}` — {mensaje}")
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
