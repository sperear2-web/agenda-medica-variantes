from django_distill import distill_path

from . import views

app_name = "reportes"

urlpatterns = [
    distill_path("", views.indice, name="indice"),
    distill_path("citas.csv", views.exportar_csv, name="exportar_csv"),
]
