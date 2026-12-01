"""Gestión de la variabilidad: consulta de características por variante.

La fuente única de verdad es config/features.json. La variante activa se toma
de settings.APP_VARIANT (variable de entorno APP_VARIANT).
"""

import json
from functools import lru_cache
from pathlib import Path

from django.conf import settings


@lru_cache(maxsize=8)
def _leer_json(ruta: str) -> dict:
    with Path(ruta).open(encoding="utf-8") as fh:
        return json.load(fh)


def cargar_configuracion() -> dict:
    """Devuelve el modelo de características declarado en features.json."""
    return _leer_json(str(settings.FEATURES_FILE))


def variante_activa() -> str:
    return settings.APP_VARIANT


def is_feature_enabled(nombre: str, variante: str | None = None) -> bool:
    """True si la característica `nombre` está activa en la variante indicada
    (por defecto, la variante activa). Características desconocidas -> False."""
    variante = variante or variante_activa()
    caracteristica = cargar_configuracion()["caracteristicas"].get(nombre)
    if caracteristica is None:
        return False
    return bool(caracteristica["variantes"].get(variante, False))


def caracteristicas_activas(variante: str | None = None) -> dict[str, bool]:
    variante = variante or variante_activa()
    return {
        nombre: is_feature_enabled(nombre, variante)
        for nombre in cargar_configuracion()["caracteristicas"]
    }


def nombre_variante(variante: str | None = None) -> str:
    variante = variante or variante_activa()
    return cargar_configuracion()["variantes"].get(variante, {}).get("nombre", variante)
