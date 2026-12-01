"""Reglas de negocio y flujo de citas (núcleo común a ambas variantes)."""

from datetime import datetime, time, timedelta

import pytest
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone

from citas.forms import CitaForm
from citas.models import Cita
from citas.services import se_solapan


def nueva_cita(paciente, especialista, fecha, hora):
    return Cita(paciente=paciente, especialista=especialista, fecha=fecha, hora=hora, motivo="X")


# --- Fecha pasada ----------------------------------------------------------------


def test_no_se_agenda_en_fecha_pasada(paciente, especialista):
    ayer = timezone.localdate() - timedelta(days=1)
    with pytest.raises(ValidationError) as error:
        nueva_cita(paciente, especialista, ayer, time(10, 0)).full_clean()
    assert "fecha" in error.value.message_dict


def test_no_se_agenda_hoy_en_una_hora_ya_transcurrida(paciente, especialista):
    hace_una_hora = timezone.localtime() - timedelta(hours=1)
    cita = nueva_cita(paciente, especialista, hace_una_hora.date(), hace_una_hora.time())
    with pytest.raises(ValidationError):
        cita.full_clean()


# --- Choque de horarios -------------------------------------------------------------


@pytest.mark.parametrize(
    ("hora_a", "hora_b", "esperado"),
    [
        (time(10, 0), time(10, 0), True),
        (time(10, 0), time(10, 29), True),
        (time(10, 0), time(10, 30), False),
        (time(10, 0), time(9, 31), True),
        (time(10, 0), time(9, 30), False),
    ],
)
def test_se_solapan_citas_de_30_minutos(hora_a, hora_b, esperado):
    hoy = timezone.localdate()
    assert se_solapan(datetime.combine(hoy, hora_a), datetime.combine(hoy, hora_b)) is esperado


def test_detecta_choque_de_horario_del_mismo_especialista(cita, otro_especialista):
    """Una cita a las 10:15 se cruza con la existente de 10:00-10:30."""
    solapada = nueva_cita(cita.paciente, cita.especialista, cita.fecha, time(10, 15))
    with pytest.raises(ValidationError, match="se cruza"):
        solapada.full_clean()


def test_no_hay_choque_con_otro_especialista_ni_en_horario_libre(cita, otro_especialista):
    nueva_cita(cita.paciente, otro_especialista, cita.fecha, time(10, 0)).full_clean()
    nueva_cita(cita.paciente, cita.especialista, cita.fecha, time(10, 30)).full_clean()


def test_una_cita_cancelada_libera_el_horario(cita):
    cita.cancelar()
    nueva_cita(cita.paciente, cita.especialista, cita.fecha, time(10, 0)).full_clean()


# --- Formulario -------------------------------------------------------------------


def test_formulario_rechaza_campos_obligatorios_vacios(usar_variante, especialista):
    usar_variante("premium")
    form = CitaForm(data={})
    assert not form.is_valid()
    for campo in ("paciente", "especialista", "fecha", "hora", "motivo"):
        assert campo in form.errors, f"'{campo}' debería ser obligatorio"


# --- Cancelación ------------------------------------------------------------------


def test_cancelar_cita_cambia_su_estado(cita):
    cita.cancelar()
    cita.refresh_from_db()
    assert cita.estado == Cita.Estado.CANCELADA
    assert cita.cancelada_en is not None


def test_no_se_puede_cancelar_una_cita_ya_cancelada(cita):
    cita.cancelar()
    with pytest.raises(ValidationError):
        cita.cancelar()


# --- Vistas -----------------------------------------------------------------------


def test_vista_agendar_crea_la_cita(cliente, usar_variante, paciente, especialista, manana):
    usar_variante("premium")
    respuesta = cliente.post(
        reverse("citas:agendar"),
        {
            "paciente": paciente.pk,
            "especialista": especialista.pk,
            "fecha": manana.isoformat(),
            "hora": "11:00",
            "motivo": "Chequeo",
        },
    )
    cita = Cita.objects.get()
    assert respuesta.status_code == 302
    assert respuesta.url == cita.get_absolute_url()
    assert cita.creado_por.username == "recepcion"


def test_vista_cancelar_por_post(cliente, cita):
    respuesta = cliente.post(reverse("citas:cancelar", args=[cita.pk]))
    cita.refresh_from_db()
    assert respuesta.status_code == 302
    assert cita.estado == Cita.Estado.CANCELADA


# --- Regresión ----------------------------------------------------------------------


def test_regresion_choque_cuando_la_nueva_cita_empieza_antes(cita):
    """Regresión: una cita a las 09:45 termina a las 10:15 y pisa la de las 10:00."""
    anterior = nueva_cita(cita.paciente, cita.especialista, cita.fecha, time(9, 45))
    with pytest.raises(ValidationError, match="se cruza"):
        anterior.full_clean()
