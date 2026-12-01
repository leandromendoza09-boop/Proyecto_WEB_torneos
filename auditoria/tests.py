from django.contrib.auth.models import Permission, User
from django.test import TestCase
from django.urls import reverse

from academias.models import Academia
from auditoria.registro import registrar


class AuditoriaTests(TestCase):
    def test_registrar_guarda_usuario_y_fecha(self):
        usuario = User.objects.create_user("ana", password="x")
        academia = Academia.objects.create(nombre="A", referente_principal="R")
        registro = registrar(usuario, "crear", academia, "detalle")
        self.assertEqual(registro.usuario_nombre, "ana")
        self.assertIsNotNone(registro.fecha_hora)

    def test_registrar_sin_sesion(self):
        from django.contrib.auth.models import AnonymousUser
        academia = Academia.objects.create(nombre="A", referente_principal="R")
        registro = registrar(AnonymousUser(), "crear", academia)
        self.assertIsNone(registro.usuario)
        self.assertIn("sin sesión", registro.usuario_nombre)

    def test_listado_requiere_permiso(self):
        usuario = User.objects.create_user("ana", password="x")
        self.client.force_login(usuario)
        self.assertEqual(self.client.get(reverse("auditoria:listado")).status_code, 403)
        usuario.user_permissions.add(Permission.objects.get(codename="view_registroauditoria"))
        usuario = User.objects.get(pk=usuario.pk)
        self.client.force_login(usuario)
        self.assertEqual(self.client.get(reverse("auditoria:listado")).status_code, 200)

    def test_listado_filtra_por_usuario(self):
        usuario = User.objects.create_user("ana", password="x", is_superuser=True)
        academia = Academia.objects.create(nombre="A", referente_principal="R")
        registrar(usuario, "crear", academia)
        registrar(None, "crear", academia)
        self.client.force_login(usuario)
        r = self.client.get(reverse("auditoria:listado"), {"usuario": "ana"})
        self.assertEqual(len(r.context["registros"]), 1)
