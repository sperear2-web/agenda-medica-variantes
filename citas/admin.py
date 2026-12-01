from django.contrib import admin

from .models import Cita, Especialista


@admin.register(Especialista)
class EspecialistaAdmin(admin.ModelAdmin):
    list_display = ("nombres", "especialidad", "principal", "activo")
    list_filter = ("especialidad", "activo")


@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display = ("fecha", "hora", "paciente", "especialista", "estado")
    list_filter = ("estado", "especialista", "fecha")
    search_fields = ("paciente__apellidos", "paciente__cedula", "motivo")
    date_hierarchy = "fecha"
