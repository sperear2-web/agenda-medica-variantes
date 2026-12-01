"""Middleware exclusivo de la exportación estática (STATIC_EXPORT=1).

django-distill genera cada página con una petición interna anónima. Para que las vistas
protegidas con @login_required puedan renderizarse en la demo publicada, este middleware
asigna un usuario demo en memoria (no se guarda en la base) y rechaza cualquier método
que no sea de lectura. Solo se agrega a MIDDLEWARE cuando STATIC_EXPORT está activo.
"""

from django.contrib.auth import get_user_model
from django.http import HttpResponseNotAllowed


class DemoEstaticaMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method not in ("GET", "HEAD"):
            return HttpResponseNotAllowed(["GET", "HEAD"])
        request.user = get_user_model()(username="demo", first_name="Demo")
        return self.get_response(request)
