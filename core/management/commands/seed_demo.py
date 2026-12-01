"""Carga datos de demostración: pacientes, especialistas, citas y un usuario demo.

Uso:
    python manage.py seed_demo            # agrega datos si la base está vacía
    python manage.py seed_demo --reset    # borra citas/pacientes/especialistas y recarga

La contraseña del usuario "demo" se toma de la variable de entorno DEMO_PASSWORD;
si no existe, se genera una aleatoria y se muestra en consola.
"""

import os
import secrets
from datetime import date, time, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from citas.models import Cita, Especialista
from core.features import is_feature_enabled
from pacientes.models import Paciente

ESPECIALISTAS = [
    ("Dra. Ana Torres", "Medicina General", True),
    ("Dr. Luis Paredes", "Pediatría", False),
    ("Dra. Carmen Vera", "Cardiología", False),
    ("Dr. Jorge Salazar", "Dermatología", False),
]

PACIENTES = [
    ("0912345671", "María", "Alvarado", date(1990, 3, 12)),
    ("0923456782", "Carlos", "Benítez", date(1985, 7, 2)),
    ("0934567893", "Lucía", "Cedeño", date(2001, 11, 23)),
    ("0945678904", "Pedro", "Díaz", date(1978, 1, 30)),
    ("0956789015", "Sofía", "Espinoza", date(1995, 5, 17)),
    ("0967890126", "Andrés", "Franco", date(2010, 9, 9)),
    ("0978901237", "Valeria", "García", date(1969, 12, 1)),
    ("0989012348", "Miguel", "Herrera", date(2003, 4, 25)),
]

MOTIVOS = ["Control general", "Dolor de cabeza", "Chequeo anual", "Seguimiento", "Consulta"]


class Command(BaseCommand):
    help = "Carga datos de ejemplo para demostración y exportación estática."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Borra los datos previos.")

    @transaction.atomic
    def handle(self, *args, **opciones):
        if opciones["reset"]:
            Cita.objects.all().delete()
            Paciente.objects.all().delete()
            Especialista.objects.all().delete()
        elif Cita.objects.exists():
            self.stdout.write(self.style.WARNING("Ya existen datos; use --reset para recargar."))
            return

        multi = is_feature_enabled("multi_especialistas")
        definidos = ESPECIALISTAS if multi else ESPECIALISTAS[:1]
        especialistas = [
            Especialista.objects.create(nombres=n, especialidad=e, principal=p)
            for n, e, p in definidos
        ]
        pacientes = [
            Paciente.objects.create(
                cedula=ced,
                nombres=nom,
                apellidos=ape,
                fecha_nacimiento=nac,
                telefono=f"09{ced[-8:]}",
                email=f"{nom.lower()}.{ape.lower()}@example.com",
            )
            for ced, nom, ape, nac in PACIENTES
        ]

        # Citas deterministas relativas a hoy. Se crean con bulk_create para poder
        # registrar también citas pasadas (atendidas), que clean() no permitiría agendar.
        hoy = timezone.localdate()
        citas = []
        for i, paciente in enumerate(pacientes):
            esp = especialistas[i % len(especialistas)]
            citas.append(
                Cita(
                    paciente=paciente,
                    especialista=esp,
                    fecha=hoy - timedelta(days=7 + i),
                    hora=time(9 + i % 4, 0),
                    motivo=MOTIVOS[i % len(MOTIVOS)],
                    estado=Cita.Estado.ATENDIDA,
                )
            )
            citas.append(
                Cita(
                    paciente=paciente,
                    especialista=esp,
                    fecha=hoy + timedelta(days=1 + i),
                    hora=time(10 + i % 5, 30 if i % 2 else 0),
                    motivo=MOTIVOS[(i + 2) % len(MOTIVOS)],
                    estado=Cita.Estado.CANCELADA if i % 4 == 3 else Cita.Estado.PROGRAMADA,
                )
            )
        Cita.objects.bulk_create(citas)

        password = self._crear_usuario_demo()
        self.stdout.write(
            self.style.SUCCESS(
                f"Datos cargados: {len(especialistas)} especialistas, {len(pacientes)} pacientes, "
                f"{len(citas)} citas."
            )
        )
        if password:
            self.stdout.write(f"Usuario demo creado -> usuario: demo  contraseña: {password}")

    def _crear_usuario_demo(self):
        User = get_user_model()
        if User.objects.filter(username="demo").exists():
            return None
        password = os.environ.get("DEMO_PASSWORD") or secrets.token_urlsafe(9)
        User.objects.create_superuser("demo", "demo@example.com", password)
        return password
