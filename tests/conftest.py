"""Fixtures compartidas. Todas las pruebas usan SQLite en memoria (pytest-django)."""

import importlib
import sys
from datetime import time, timedelta

import pytest
from django.conf import settings
from django.test import override_settings
from django.urls import clear_url_caches
from django.utils import timezone

from citas.models import Cita, Especialista
from pacientes.models import Paciente

# Módulos de URLs que deciden rutas al importarse (según la variante o el prefijo).
MODULOS_URLS = ("core.urls", "pacientes.urls", "citas.urls", "reportes.urls")


def recargar_urls():
    """Vuelve a importar las URLs para que reflejen la configuración actual."""
    clear_url_caches()
    for nombre in (*MODULOS_URLS, settings.ROOT_URLCONF):
        if nombre in sys.modules:
            importlib.reload(sys.modules[nombre])


@pytest.fixture
def configurar():
    """Aplica settings temporales y recarga las URLs; todo se revierte al terminar.

    Ejemplo:  configurar(APP_VARIANT="premium")
    """
    activos = []

    def _configurar(**opciones):
        override = override_settings(**opciones)
        override.enable()
        activos.append(override)
        recargar_urls()

    yield _configurar
    while activos:
        activos.pop().disable()
    recargar_urls()


@pytest.fixture
def usar_variante(configurar):
    """Activa una variante del producto durante la prueba."""
    return lambda nombre: configurar(APP_VARIANT=nombre)


@pytest.fixture
def manana():
    return timezone.localdate() + timedelta(days=1)


@pytest.fixture
def especialista(db):
    return Especialista.objects.create(
        nombres="Dra. Ana Torres", especialidad="Medicina General", principal=True
    )


@pytest.fixture
def otro_especialista(db):
    return Especialista.objects.create(nombres="Dr. Luis Paredes", especialidad="Pediatría")


@pytest.fixture
def paciente(db):
    return Paciente.objects.create(cedula="0912345671", nombres="María", apellidos="Alvarado")


@pytest.fixture
def cita(paciente, especialista, manana):
    return Cita.objects.create(
        paciente=paciente,
        especialista=especialista,
        fecha=manana,
        hora=time(10, 0),
        motivo="Control",
    )


@pytest.fixture
def usuario(django_user_model):
    return django_user_model.objects.create_user("recepcion", password="clave-solo-para-pruebas")


@pytest.fixture
def cliente(client, usuario):
    """Cliente HTTP con sesión iniciada."""
    client.force_login(usuario)
    return client
