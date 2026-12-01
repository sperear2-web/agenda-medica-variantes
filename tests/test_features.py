"""Gestión de la variabilidad: características por variante y su efecto en la aplicación."""

import json

import pytest
from django.conf import settings
from django.urls import reverse

from citas.forms import CitaForm
from citas.models import Cita
from core.features import caracteristicas_activas, is_feature_enabled


@pytest.mark.parametrize(
    ("caracteristica", "variante", "esperado"),
    [
        ("login", "basica", True),
        ("login", "premium", True),
        ("pacientes", "basica", True),
        ("citas", "premium", True),
        ("multi_especialistas", "basica", False),
        ("multi_especialistas", "premium", True),
        ("reportes", "basica", False),
        ("reportes", "premium", True),
        ("exportacion", "basica", False),
        ("exportacion", "premium", True),
    ],
)
def test_is_feature_enabled_por_variante(caracteristica, variante, esperado):
    assert is_feature_enabled(caracteristica, variante) is esperado


def test_is_feature_enabled_usa_la_variante_activa(usar_variante):
    usar_variante("basica")
    assert not is_feature_enabled("reportes")
    usar_variante("premium")
    assert is_feature_enabled("reportes")


def test_caracteristica_desconocida_esta_deshabilitada():
    assert is_feature_enabled("no_existe", "premium") is False


def test_obligatorias_activas_en_todas_las_variantes():
    modelo = json.loads(settings.FEATURES_FILE.read_text(encoding="utf-8"))
    for variante in modelo["variantes"]:
        activas = caracteristicas_activas(variante)
        for nombre, c in modelo["caracteristicas"].items():
            if c["tipo"] == "obligatoria":
                assert activas[nombre], f"{nombre} es obligatoria y falta en {variante}"


@pytest.mark.parametrize(("variante", "estado"), [("basica", 404), ("premium", 200)])
def test_pagina_de_especialistas_segun_variante(cliente, usar_variante, variante, estado):
    usar_variante(variante)
    assert cliente.get(reverse("citas:especialistas")).status_code == estado


def test_basica_asigna_el_especialista_principal(
    usar_variante, paciente, especialista, otro_especialista, manana
):
    usar_variante("basica")
    form = CitaForm(
        data={"paciente": paciente.pk, "fecha": manana, "hora": "09:00", "motivo": "Consulta"}
    )
    assert "especialista" not in form.fields
    assert form.is_valid(), form.errors
    assert form.save().especialista == especialista


@pytest.mark.parametrize("variante", ["basica", "premium"])
def test_la_plantilla_muestra_la_variante_activa(cliente, usar_variante, variante):
    usar_variante(variante)
    respuesta = cliente.get(reverse("core:inicio"))
    assert respuesta.context["APP_VARIANT"] == variante
    assert (b"Especialistas</a>" in respuesta.content) is (variante == "premium")


def test_cita_queda_registrada_en_ambas_variantes(usar_variante, cita):
    """El núcleo (modelo de citas) es el mismo código en las dos variantes."""
    for variante in ("basica", "premium"):
        usar_variante(variante)
        assert Cita.objects.filter(pk=cita.pk).exists()
