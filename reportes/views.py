from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse
from django.shortcuts import render

from core.features import is_feature_enabled

from .services import escribir_csv, estadisticas


@login_required
def indice(request):
    # Característica opcional: si la variante no la incluye, la vista no existe (404).
    if not is_feature_enabled("reportes"):
        raise Http404("Característica no disponible en esta variante.")
    return render(request, "reportes/indice.html", {"stats": estadisticas()})


@login_required
def exportar_csv(request):
    if not is_feature_enabled("exportacion"):
        raise Http404("Característica no disponible en esta variante.")
    respuesta = HttpResponse(content_type="text/csv; charset=utf-8")
    respuesta["Content-Disposition"] = 'attachment; filename="citas.csv"'
    escribir_csv(respuesta)
    return respuesta
