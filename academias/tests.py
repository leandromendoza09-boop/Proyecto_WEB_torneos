from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from auditoria.models import RegistroAuditoria
from organizadores.roles import GRUPO_ADMINISTRADORES

from .models import Academia


class AcademiaTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user("admin", password="x")
        self.admin.groups.add(Group.objects.get(name=GRUPO_ADMINISTRADORES))
        self.client.force_login(self.admin)

    def test_crear_registra_responsable_y_auditoria(self):
        self.client.post(reverse("academias:nueva"), {"nombre": "Norte", "referente_principal": "Prof"})
        academia = Academia.objects.get(nombre="Norte")
        self.assertEqual(academia.creado_por, self.admin)
        self.assertEqual(academia.modificado_por, self.admin)
        self.assertTrue(RegistroAuditoria.objects.filter(accion="crear", objeto_repr="Norte", usuario=self.admin).exists())

    def test_editar_guarda_detalle_del_cambio(self):
        academia = Academia.objects.create(nombre="Norte", referente_principal="Prof")
        self.client.post(reverse("academias:editar", args=[academia.pk]), {"nombre": "Norte 2", "referente_principal": "Prof"})
        registro = RegistroAuditoria.objects.get(accion="modificar")
        self.assertIn("Norte → Norte 2", registro.detalle)

    def test_usuario_sin_permiso_no_accede(self):
        otro = User.objects.create_user("otro", password="x")
        self.client.force_login(otro)
        self.assertEqual(self.client.get(reverse("academias:listado")).status_code, 403)

    def test_eliminar(self):
        academia = Academia.objects.create(nombre="Norte", referente_principal="Prof")
        self.client.post(reverse("academias:eliminar", args=[academia.pk]))
        self.assertFalse(Academia.objects.exists())
        self.assertTrue(RegistroAuditoria.objects.filter(accion="eliminar").exists())
