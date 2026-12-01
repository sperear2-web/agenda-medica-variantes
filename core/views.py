from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from citas.models import Cita
from pacientes.models import Paciente


@login_required
def inicio(request):
    hoy = timezone.localdate()
    proximas = (
        Cita.objects.filter(fecha__gte=hoy, estado=Cita.Estado.PROGRAMADA)
        .select_related("paciente", "especialista")
        .order_by("fecha", "hora")[:5]
    )
    contexto = {
        "total_pacientes": Paciente.objects.count(),
        "citas_programadas": Cita.objects.filter(estado=Cita.Estado.PROGRAMADA).count(),
        "citas_hoy": Cita.objects.filter(fecha=hoy).exclude(estado=Cita.Estado.CANCELADA).count(),
        "proximas": proximas,
    }
    return render(request, "core/inicio.html", contexto)
