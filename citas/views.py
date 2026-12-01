from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from core.features import is_feature_enabled

from .forms import CitaForm
from .models import Cita, Especialista


@login_required
def listado(request):
    citas = Cita.objects.select_related("paciente", "especialista")
    estado = request.GET.get("estado")
    if estado in Cita.Estado.values:
        citas = citas.filter(estado=estado)
    return render(
        request,
        "citas/listado.html",
        {"citas": citas, "estados": Cita.Estado.choices, "estado_actual": estado},
    )


@login_required
def detalle(request, pk):
    cita = get_object_or_404(Cita.objects.select_related("paciente", "especialista"), pk=pk)
    return render(request, "citas/detalle.html", {"cita": cita})


@login_required
def agendar(request):
    form = CitaForm(request.POST or None, initial={"paciente": request.GET.get("paciente")})
    if request.method == "POST" and form.is_valid():
        cita = form.save(commit=False)
        cita.creado_por = request.user
        cita.save()
        messages.success(request, "Cita agendada correctamente.")
        return redirect(cita)
    return render(request, "citas/formulario.html", {"form": form})


@login_required
def cancelar(request, pk):
    cita = get_object_or_404(Cita.objects.select_related("paciente", "especialista"), pk=pk)
    if request.method == "POST":
        try:
            cita.cancelar()
            messages.success(request, "La cita fue cancelada.")
        except ValidationError as exc:
            messages.error(request, exc.messages[0])
        return redirect(cita)
    return render(request, "citas/cancelar.html", {"cita": cita})


@login_required
def especialistas(request):
    # Característica opcional: si la variante no la incluye, la vista no existe (404).
    if not is_feature_enabled("multi_especialistas"):
        raise Http404("Característica no disponible en esta variante.")
    return render(
        request,
        "citas/especialistas.html",
        {"especialistas": Especialista.objects.filter(activo=True)},
    )
