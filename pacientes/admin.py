from django.contrib import admin

from .models import Paciente


@admin.register(Paciente)
class PacienteAdmin(admin.ModelAdmin):
    list_display = ("cedula", "apellidos", "nombres", "telefono", "email")
    search_fields = ("cedula", "apellidos", "nombres")
