from django.urls import path
from django_distill import distill_path

from core.features import is_feature_enabled

from . import views
from .models import Cita

app_name = "citas"


def ids_citas():
    """Páginas de detalle a generar en la exportación estática."""
    return [(pk,) for pk in Cita.objects.values_list("pk", flat=True)]


# La página de especialistas solo se exporta si la variante incluye la característica.
ruta_especialistas = distill_path if is_feature_enabled("multi_especialistas") else path

urlpatterns = [
    distill_path("", views.listado, name="listado"),
    path("agendar/", views.agendar, name="agendar"),
    distill_path("<int:pk>/", views.detalle, name="detalle", distill_func=ids_citas),
    path("<int:pk>/cancelar/", views.cancelar, name="cancelar"),
    ruta_especialistas("especialistas/", views.especialistas, name="especialistas"),
]
