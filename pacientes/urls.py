from django.urls import path
from django_distill import distill_path

from . import views
from .models import Paciente

app_name = "pacientes"


def ids_pacientes():
    """Páginas de detalle a generar en la exportación estática."""
    return [(pk,) for pk in Paciente.objects.values_list("pk", flat=True)]


urlpatterns = [
    distill_path("", views.listado, name="listado"),
    path("nuevo/", views.crear, name="crear"),
    distill_path("<int:pk>/", views.detalle, name="detalle", distill_func=ids_pacientes),
]
