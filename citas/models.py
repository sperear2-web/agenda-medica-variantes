from datetime import datetime

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone

from .services import hay_choque


class Especialista(models.Model):
    nombres = models.CharField(max_length=150)
    especialidad = models.CharField(max_length=100)
    principal = models.BooleanField(
        default=False,
        help_text="Especialista único usado cuando la variante no tiene múltiples especialistas.",
    )
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["-principal", "nombres"]

    def __str__(self):
        return f"{self.nombres} ({self.especialidad})"

    @classmethod
    def obtener_principal(cls):
        return cls.objects.filter(activo=True).order_by("-principal", "pk").first()


class Cita(models.Model):
    class Estado(models.TextChoices):
        PROGRAMADA = "programada", "Programada"
        CANCELADA = "cancelada", "Cancelada"
        ATENDIDA = "atendida", "Atendida"

    paciente = models.ForeignKey(
        "pacientes.Paciente", on_delete=models.PROTECT, related_name="citas"
    )
    especialista = models.ForeignKey(Especialista, on_delete=models.PROTECT, related_name="citas")
    fecha = models.DateField()
    hora = models.TimeField()
    motivo = models.CharField(max_length=200)
    estado = models.CharField(max_length=12, choices=Estado.choices, default=Estado.PROGRAMADA)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    creada = models.DateTimeField(auto_now_add=True)
    cancelada_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["fecha", "hora"]

    def __str__(self):
        return f"{self.fecha:%Y-%m-%d} {self.hora:%H:%M} - {self.paciente} con {self.especialista}"

    def get_absolute_url(self):
        return reverse("citas:detalle", args=[self.pk])

    @property
    def inicio(self):
        return timezone.make_aware(datetime.combine(self.fecha, self.hora))

    def clean(self):
        """Reglas de negocio: no agendar en el pasado ni con choque de horario."""
        super().clean()
        if self.fecha is None or self.hora is None or self.estado != self.Estado.PROGRAMADA:
            return
        if self.inicio <= timezone.now():
            raise ValidationError(
                {"fecha": "No se puede agendar una cita en una fecha u hora pasada."}
            )
        if self.especialista_id and hay_choque(
            self.especialista_id, self.fecha, self.hora, excluir_id=self.pk
        ):
            raise ValidationError("El especialista ya tiene una cita que se cruza con ese horario.")

    def cancelar(self):
        if self.estado != self.Estado.PROGRAMADA:
            raise ValidationError("Solo se pueden cancelar citas programadas.")
        self.estado = self.Estado.CANCELADA
        self.cancelada_en = timezone.now()
        self.save(update_fields=["estado", "cancelada_en"])
