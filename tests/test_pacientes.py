"""Autenticación y gestión de pacientes."""

import pytest
from django.urls import reverse

from pacientes.forms import PacienteForm
from pacientes.models import Paciente


@pytest.mark.parametrize("ruta", ["core:inicio", "pacientes:listado", "citas:listado"])
def test_las_vistas_requieren_inicio_de_sesion(client, db, ruta):
    respuesta = client.get(reverse(ruta))
    assert respuesta.status_code == 302
    assert respuesta.url.startswith(reverse("login"))


def test_login_con_credenciales_validas(client, usuario):
    respuesta = client.post(
        reverse("login"), {"username": "recepcion", "password": "clave-solo-para-pruebas"}
    )
    assert respuesta.status_code == 302
    assert respuesta.url == reverse("core:inicio")


def test_registrar_paciente(cliente):
    datos = {"cedula": "0999999999", "nombres": "Ana", "apellidos": "Ruiz", "email": "a@b.ec"}
    respuesta = cliente.post(reverse("pacientes:crear"), datos)
    paciente = Paciente.objects.get(cedula="0999999999")
    assert respuesta.status_code == 302
    assert respuesta.url == paciente.get_absolute_url()


def test_la_cedula_es_unica(paciente):
    form = PacienteForm(data={"cedula": paciente.cedula, "nombres": "Otro", "apellidos": "X"})
    assert not form.is_valid()
    assert "cedula" in form.errors
