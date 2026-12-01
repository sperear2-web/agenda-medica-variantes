"""Cálculo de estadísticas y exportación de citas (característica opcional)."""

import csv
from datetime import timedelta

from django.db.models import Count
from django.utils import timezone

from citas.models import Cita

COLUMNAS_CSV = [
    "id",
    "fecha",
    "hora",
    "paciente",
    "cedula",
    "especialista",
    "especialidad",
    "estado",
    "motivo",
]


def estadisticas() -> dict:
    hoy = timezone.localdate()
    total = Cita.objects.count()
    por_estado = {valor: 0 for valor, _ in Cita.Estado.choices}
    for fila in Cita.objects.values("estado").annotate(n=Count("id")):
        por_estado[fila["estado"]] = fila["n"]
    por_especialista = list(
        Cita.objects.values("especialista__nombres", "especialista__especialidad")
        .annotate(n=Count("id"))
        .order_by("-n", "especialista__nombres")
    )
    proximos_7_dias = Cita.objects.filter(
        fecha__range=(hoy, hoy + timedelta(days=7)), estado=Cita.Estado.PROGRAMADA
    ).count()
    tasa_cancelacion = round(100 * por_estado[Cita.Estado.CANCELADA] / total, 1) if total else 0.0
    return {
        "total": total,
        "por_estado": [(etiqueta, por_estado[valor]) for valor, etiqueta in Cita.Estado.choices],
        "por_especialista": por_especialista,
        "proximos_7_dias": proximos_7_dias,
        "tasa_cancelacion": tasa_cancelacion,
    }


def escribir_csv(destino) -> None:
    """Escribe todas las citas en formato CSV sobre un objeto tipo archivo."""
    writer = csv.writer(destino)
    writer.writerow(COLUMNAS_CSV)
    for c in Cita.objects.select_related("paciente", "especialista").order_by("fecha", "hora"):
        writer.writerow(
            [
                c.pk,
                c.fecha.isoformat(),
                c.hora.strftime("%H:%M"),
                c.paciente.nombre_completo,
                c.paciente.cedula,
                c.especialista.nombres,
                c.especialista.especialidad,
                c.get_estado_display(),
                c.motivo,
            ]
        )
