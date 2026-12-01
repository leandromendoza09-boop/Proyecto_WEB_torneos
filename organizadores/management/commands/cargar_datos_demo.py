from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from django.utils import timezone

from academias.models import Academia
from categorias.models import Categoria
from inscripciones.models import Inscripcion
from organizadores.models import Organizador
from organizadores.roles import GRUPO_ADMINISTRADORES
from torneos.models import Torneo

User = get_user_model()
CLAVE = "demo1234"


class Command(BaseCommand):
    help = "Carga usuarios, academias, un torneo e inscripciones de ejemplo para probar el sistema."

    def handle(self, *args, **options):
        admin, creado = User.objects.get_or_create(
            username="admin_plataforma",
            defaults={"first_name": "Ana", "last_name": "Administradora", "email": "admin@example.com"},
        )
        if creado:
            admin.set_password(CLAVE)
            admin.save()
        admin.groups.add(Group.objects.get(name=GRUPO_ADMINISTRADORES))

        academia, _ = Academia.objects.get_or_create(
            nombre="Academia Norte", defaults={"referente_principal": "Prof. Pérez", "correo_institucional": "norte@example.com"},
        )
        Academia.objects.get_or_create(nombre="Academia Sur", defaults={"referente_principal": "Prof. Gómez"})
        Academia.objects.get_or_create(nombre="Academia Este", defaults={"referente_principal": "Prof. Díaz"})

        org_user, creado = User.objects.get_or_create(
            username="organizador_demo",
            defaults={"first_name": "Oscar", "last_name": "Organizador", "email": "organizador@example.com"},
        )
        if creado:
            org_user.set_password(CLAVE)
            org_user.save()
        Organizador.objects.get_or_create(
            usuario=org_user,
            defaults={"academia": academia, "dni": "30111222", "fecha_nacimiento": "1990-05-10",
                      "estado": Organizador.HABILITADO, "creado_por": admin, "modificado_por": admin},
        )

        if not Torneo.objects.filter(nombre="Copa Demo").exists():
            torneo = Torneo.objects.create(
                academia=academia, nombre="Copa Demo", descripcion="Torneo de ejemplo.",
                fecha_evento=timezone.localdate() + timedelta(days=30), localidad="Resistencia",
                direccion="Av. Siempreviva 123",
                apertura_inscripciones=timezone.now() - timedelta(days=1),
                correo_contacto="organizador@example.com", creado_por=org_user, modificado_por=org_user,
            )
            categoria = Categoria.objects.get(torneo=torneo, cinturon="blanco", division_peso="hasta_70")
            for i, (nombre, apellido) in enumerate([("Juan", "Ruiz"), ("Luis", "Mora")], start=1):
                Inscripcion.objects.create(
                    categoria=categoria, academia=academia, nombre=nombre, apellido=apellido,
                    dni=f"4000000{i}", fecha_nacimiento="2000-01-01", peso=Decimal("68.5"),
                    profesor_a_cargo="Prof. Pérez", correo=f"{apellido.lower()}@example.com",
                )

        self.stdout.write(self.style.SUCCESS(
            f"Datos de demostración listos.\n"
            f"  Administrador de plataforma: admin_plataforma / {CLAVE}\n"
            f"  Organizador habilitado:      organizador_demo / {CLAVE}"
        ))
