from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from academias.models import Academia
from auditoria.models import RegistroAuditoria

from .models import Organizador
from .roles import GRUPO_ADMINISTRADORES


def datos_registro(academia, **extra):
    datos = {
        "username": "oscar", "first_name": "Oscar", "last_name": "Org", "email": "o@example.com",
        "password1": "Clave-segura-123", "password2": "Clave-segura-123",
        "dni": "30111222", "fecha_nacimiento": "1990-05-10", "academia": academia.pk,
    }
    datos.update(extra)
    return datos


class OrganizadoresTests(TestCase):
    def setUp(self):
        self.academia = Academia.objects.create(nombre="Norte", referente_principal="Prof")
        self.admin = User.objects.create_user("admin", password="x")
        self.admin.groups.add(Group.objects.get(name=GRUPO_ADMINISTRADORES))

    def registrar(self):
        return self.client.post(reverse("organizadores:registro"), datos_registro(self.academia))

    def test_grupo_administradores_tiene_el_permiso(self):
        self.assertTrue(self.admin.has_perm("organizadores.habilitar_organizador"))
        self.assertFalse(self.admin.is_superuser)

    def test_registro_queda_pendiente(self):
        self.registrar()
        organizador = Organizador.objects.get(usuario__username="oscar")
        self.assertEqual(organizador.estado, Organizador.PENDIENTE)
        self.assertTrue(RegistroAuditoria.objects.filter(modelo="organizadores.Organizador", accion="crear").exists())

    def test_registro_rechaza_menor_y_dni_repetido(self):
        r = self.client.post(reverse("organizadores:registro"), datos_registro(self.academia, fecha_nacimiento="2015-01-01"))
        self.assertContains(r, "mayor de edad")
        self.registrar()
        otra = Academia.objects.create(nombre="Sur", referente_principal="P")
        r = self.client.post(reverse("organizadores:registro"), datos_registro(otra, username="otro"))
        self.assertContains(r, "Ya existe un organizador con ese DNI")

    def test_academia_con_organizador_no_se_ofrece(self):
        self.registrar()
        r = self.client.get(reverse("organizadores:registro"))
        self.assertNotIn(self.academia, r.context["form"].fields["academia"].queryset)

    def test_administrador_habilita_e_inhabilita_con_auditoria(self):
        self.registrar()
        organizador = Organizador.objects.get()
        self.client.force_login(self.admin)
        self.client.post(reverse("organizadores:habilitar", args=[organizador.pk]))
        organizador.refresh_from_db()
        self.assertEqual(organizador.estado, Organizador.HABILITADO)
        self.assertEqual(organizador.modificado_por, self.admin)
        registro = RegistroAuditoria.objects.filter(accion="habilitar").get()
        self.assertEqual(registro.usuario, self.admin)
        self.client.post(reverse("organizadores:inhabilitar", args=[organizador.pk]))
        organizador.refresh_from_db()
        self.assertEqual(organizador.estado, Organizador.INHABILITADO)

    def test_usuario_comun_no_puede_habilitar(self):
        self.registrar()
        organizador = Organizador.objects.get()
        self.client.force_login(User.objects.get(username="oscar"))
        r = self.client.post(reverse("organizadores:habilitar", args=[organizador.pk]))
        self.assertEqual(r.status_code, 403)
        organizador.refresh_from_db()
        self.assertEqual(organizador.estado, Organizador.PENDIENTE)

    def test_panel_segun_estado(self):
        self.registrar()
        self.client.force_login(User.objects.get(username="oscar"))
        self.assertContains(self.client.get(reverse("organizadores:panel")), "en revisión")
