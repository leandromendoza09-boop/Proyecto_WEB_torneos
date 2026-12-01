from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from academias.models import Academia
from auditoria.models import RegistroAuditoria
from categorias.models import Categoria
from organizadores.models import Organizador

from .models import Torneo


def crear_organizador(username, academia, estado=Organizador.HABILITADO, dni="1"):
    usuario = User.objects.create_user(username, password="x", email=f"{username}@example.com")
    Organizador.objects.create(usuario=usuario, academia=academia, dni=dni,
                               fecha_nacimiento="1990-01-01", estado=estado)
    return usuario


def datos_torneo(**extra):
    datos = {
        "nombre": "Copa", "descripcion": "d",
        "fecha_evento": (timezone.localdate() + timedelta(days=20)).isoformat(),
        "localidad": "Resistencia", "direccion": "Calle 1",
        "apertura_inscripciones": (timezone.localtime() - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M"),
        "correo_contacto": "c@example.com",
    }
    datos.update(extra)
    return datos


class TorneoTests(TestCase):
    def setUp(self):
        self.academia = Academia.objects.create(nombre="Norte", referente_principal="P")
        self.otra = Academia.objects.create(nombre="Sur", referente_principal="P")
        self.org = crear_organizador("org", self.academia, dni="1")
        self.org2 = crear_organizador("org2", self.otra, dni="2")

    def crear(self):
        self.client.force_login(self.org)
        return self.client.post(reverse("torneos:nuevo"), datos_torneo())

    def test_crear_genera_diez_categorias_y_auditoria(self):
        self.crear()
        torneo = Torneo.objects.get()
        self.assertEqual(torneo.academia, self.academia)
        self.assertEqual(torneo.creado_por, self.org)
        self.assertEqual(torneo.categorias.count(), 10)
        self.assertTrue(RegistroAuditoria.objects.filter(accion="crear", modelo="torneos.Torneo", usuario=self.org).exists())

    def test_organizador_pendiente_no_puede_crear(self):
        pendiente = crear_organizador("pend", Academia.objects.create(nombre="X", referente_principal="P"),
                                      estado=Organizador.PENDIENTE, dni="3")
        self.client.force_login(pendiente)
        self.assertEqual(self.client.post(reverse("torneos:nuevo"), datos_torneo()).status_code, 403)
        self.assertFalse(Torneo.objects.exists())

    def test_anonimo_es_redirigido_al_login(self):
        r = self.client.get(reverse("torneos:nuevo"))
        self.assertEqual(r.status_code, 302)
        self.assertIn("/accounts/login/", r.url)

    def test_editar_registra_cambios_y_responsable(self):
        self.crear()
        torneo = Torneo.objects.get()
        self.client.post(reverse("torneos:editar", args=[torneo.pk]), datos_torneo(nombre="Copa 2"))
        torneo.refresh_from_db()
        self.assertEqual(torneo.nombre, "Copa 2")
        self.assertEqual(torneo.modificado_por, self.org)
        self.assertIn("Copa → Copa 2", RegistroAuditoria.objects.get(accion="modificar").detalle)

    def test_formulario_de_edicion_muestra_valores_actuales(self):
        self.crear()
        torneo = Torneo.objects.get()
        r = self.client.get(reverse("torneos:editar", args=[torneo.pk]))
        self.assertContains(r, f'value="{torneo.fecha_evento.isoformat()}"')
        self.assertContains(r, "datetime-local")

    def test_no_se_puede_tocar_torneo_de_otra_academia(self):
        self.crear()
        torneo = Torneo.objects.get()
        self.client.force_login(self.org2)
        self.assertEqual(self.client.get(reverse("torneos:gestionar", args=[torneo.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("torneos:cerrar_inscripciones", args=[torneo.pk])).status_code, 404)

    def test_cerrar_inscripciones(self):
        self.crear()
        torneo = Torneo.objects.get()
        self.client.post(reverse("torneos:cerrar_inscripciones", args=[torneo.pk]))
        torneo.refresh_from_db()
        self.assertTrue(torneo.inscripciones_cerradas)
        self.assertIsNotNone(torneo.fecha_cierre_real)
        self.assertEqual(torneo.modificado_por, self.org)

    def test_eliminar_torneo_sin_inscripciones(self):
        self.crear()
        torneo = Torneo.objects.get()
        self.client.post(reverse("torneos:eliminar", args=[torneo.pk]))
        self.assertFalse(Torneo.objects.exists())
        self.assertFalse(Categoria.objects.exists())

    def test_paginas_publicas(self):
        self.crear()
        torneo = Torneo.objects.get()
        self.client.logout()
        self.assertContains(self.client.get(reverse("torneos:lista")), "Copa")
        self.assertContains(self.client.get(reverse("torneos:detalle", args=[torneo.pk])), "Inscribirme")
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
