"""Lógica de dominio de citas, aislada para poder probarla de forma unitaria."""

from datetime import date, datetime, time, timedelta

DURACION_CITA = timedelta(minutes=30)


def se_solapan(inicio_a: datetime, inicio_b: datetime, duracion: timedelta = DURACION_CITA) -> bool:
    """Dos citas de igual duración se solapan si sus inicios distan menos que la duración."""
    return abs(inicio_a - inicio_b) < duracion


def hay_choque(
    especialista_id: int, fecha: date, hora: time, excluir_id: int | None = None
) -> bool:
    """True si el especialista ya tiene una cita no cancelada que se cruza con fecha/hora."""
    from .models import Cita  # import diferido: evita el ciclo models <-> services

    otras = Cita.objects.filter(especialista_id=especialista_id, fecha=fecha).exclude(
        estado=Cita.Estado.CANCELADA
    )
    if excluir_id:
        otras = otras.exclude(pk=excluir_id)
    # Consulta directa en la base: evita cargar y comparar cada cita en Python.
    return otras.filter(hora=hora).exists()
