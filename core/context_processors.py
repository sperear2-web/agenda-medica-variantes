from django.conf import settings

from .features import caracteristicas_activas, nombre_variante, variante_activa


def variante(request):
    """Expone la variante y sus características a todas las plantillas."""
    return {
        "APP_VARIANT": variante_activa(),
        "APP_VARIANT_NOMBRE": nombre_variante(),
        "FEATURES": caracteristicas_activas(),
        "DEMO_ESTATICA": settings.STATIC_EXPORT,
    }
