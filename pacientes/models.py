from django.db import models
from django.urls import reverse


class Paciente(models.Model):
    cedula = models.CharField("cédula", max_length=13, unique=True)
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    fecha_nacimiento = models.DateField("fecha de nacimiento", null=True, blank=True)
    telefono = models.CharField("teléfono", max_length=20, blank=True)
    email = models.EmailField(blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["apellidos", "nombres"]

    def __str__(self):
        return f"{self.apellidos}, {self.nombres}"

    def get_absolute_url(self):
        return reverse("pacientes:detalle", args=[self.pk])

    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"
