from django_distill import distill_path

from . import views

app_name = "core"

urlpatterns = [
    distill_path("", views.inicio, name="inicio"),
]
