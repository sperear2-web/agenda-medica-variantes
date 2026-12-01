"""Modo de exportación estática usado para publicar la demo en GitHub Pages."""

import pytest
from django.conf import settings
from django.test import Client
from django.urls import reverse

MIDDLEWARE_DEMO = [*settings.MIDDLEWARE, "core.middleware.DemoEstaticaMiddleware"]


@pytest.fixture
def modo_estatico(configurar, db):
    configurar(STATIC_EXPORT=True, MIDDLEWARE=MIDDLEWARE_DEMO)
    return Client()  # cliente anónimo: la exportación no inicia sesión


def test_modo_estatico_renderiza_sin_login_y_en_solo_lectura(modo_estatico):
    respuesta = modo_estatico.get(reverse("core:inicio"))
    assert respuesta.status_code == 200
    contenido = respuesta.content.decode()
    assert "Demo estática de solo lectura" in contenido
    assert "Agendar cita" not in contenido  # sin acciones que requieran servidor


def test_modo_estatico_rechaza_escrituras(modo_estatico, paciente):
    respuesta = modo_estatico.post(reverse("pacientes:crear"), {"cedula": "1"})
    assert respuesta.status_code == 405


def test_url_prefix_publica_las_rutas_bajo_un_subdirectorio(configurar):
    configurar(URL_PREFIX="mi-repo/basica")
    assert reverse("core:inicio") == "/mi-repo/basica/"
    assert reverse("citas:detalle", args=[3]) == "/mi-repo/basica/citas/3/"
