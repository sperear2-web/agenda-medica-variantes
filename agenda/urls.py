"""Rutas raíz.

- Las rutas de características opcionales se incluyen solo si la variante activa las
  habilita (inclusión condicional de URLs).
- Si URL_PREFIX está definido (exportación a GitHub Pages), todas las rutas se publican
  bajo ese prefijo, de modo que los enlaces generados funcionan en un subdirectorio.
"""

from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from core.features import is_feature_enabled

rutas = [
    path("admin/", admin.site.urls),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", include("core.urls")),
    path("pacientes/", include("pacientes.urls")),
    path("citas/", include("citas.urls")),
]

if is_feature_enabled("reportes"):
    rutas.append(path("reportes/", include("reportes.urls")))

urlpatterns = [path(f"{settings.URL_PREFIX}/", include(rutas))] if settings.URL_PREFIX else rutas
