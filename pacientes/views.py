from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PacienteForm
from .models import Paciente


@login_required
def listado(request):
    return render(request, "pacientes/listado.html", {"pacientes": Paciente.objects.all()})


@login_required
def detalle(request, pk):
    paciente = get_object_or_404(Paciente, pk=pk)
    citas = paciente.citas.select_related("especialista").order_by("-fecha", "-hora")
    return render(request, "pacientes/detalle.html", {"paciente": paciente, "citas": citas})


@login_required
def crear(request):
    form = PacienteForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        paciente = form.save()
        messages.success(request, f"Paciente {paciente.nombre_completo} registrado.")
        return redirect(paciente)
    return render(request, "pacientes/formulario.html", {"form": form})
