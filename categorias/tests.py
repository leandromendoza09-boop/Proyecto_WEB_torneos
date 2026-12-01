from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from academias.models import Academia
from auditoria.models import RegistroAuditoria
from inscripciones.models import Inscripcion
from organizadores.models import Organizador
from torneos.models import Torneo

from .models import Categoria


class CategoriaTests(TestCase):
    def setUp(self):
        self.academia = Academia.objects.create(nombre="Norte", referente_principal="P")
        self.otra = Academia.objects.create(nombre="Sur", referente_principal="P")
        self.org = User.objects.create_user("org", password="x")
        Organizador.objects.create(usuario=self.org, academia=self.academia, dni="1",
                                   fecha_nacimiento="1990-01-01", estado=Organizador.HABILITADO)
        self.torneo = Torneo.objects.create(
            academia=self.academia, nombre="Copa", descripcion="d",
            fecha_evento=timezone.localdate() + timedelta(days=30), localidad="L", direccion="D",
            apertura_inscripciones=timezone.now() - timedelta(days=1), correo_contacto="c@example.com",
            creado_por=self.org, modificado_por=self.org,
        )
        self.categoria = self.torneo.categorias.get(cinturon="blanco", division_peso="hasta_70")
        self.client.force_login(self.org)

    def inscribir(self, dni="1"):
        return Inscripcion.objects.create(
            categoria=self.categoria, academia=self.academia, nombre="J", apellido="R", dni=dni,
            fecha_nacimiento="2000-01-01", peso=Decimal("65"), profesor_a_cargo="P", correo="a@b.com",
        )

    def test_las_categorias_iniciales_quedan_con_creador(self):
        self.assertEqual(self.categoria.creado_por, self.org)
        self.assertTrue(self.categoria.habilitada)

    def test_inhabilitar_y_habilitar(self):
        url = reverse("categorias:alternar", args=[self.categoria.pk])
        self.client.post(url)
        self.categoria.refresh_from_db()
        self.assertFalse(self.categoria.habilitada)
        self.assertEqual(self.categoria.modificado_por, self.org)
        self.assertTrue(RegistroAuditoria.objects.filter(accion="inhabilitar", usuario=self.org).exists())
        self.client.post(url)
        self.categoria.refresh_from_db()
        self.assertTrue(self.categoria.habilitada)
        self.assertTrue(RegistroAuditoria.objects.filter(accion="habilitar").exists())

    def test_modificar_cupo(self):
        self.client.post(reverse("categorias:editar", args=[self.categoria.pk]),
                         {"cinturon": "blanco", "division_peso": "hasta_70", "cupo_maximo": 8, "habilitada": "on"})
        self.categoria.refresh_from_db()
        self.assertEqual(self.categoria.cupo_maximo, 8)
        self.assertIn("16 → 8", RegistroAuditoria.objects.get(accion="modificar", modelo="categorias.Categoria").detalle)

    def test_no_baja_cupo_por_debajo_de_los_inscriptos(self):
        self.inscribir("1"); self.inscribir("2")
        r = self.client.post(reverse("categorias:editar", args=[self.categoria.pk]),
                             {"cinturon": "blanco", "division_peso": "hasta_70", "cupo_maximo": 1, "habilitada": "on"})
        self.assertContains(r, "No podés bajar el cupo")

    def test_con_inscriptos_no_cambia_cinturon(self):
        self.inscribir()
        self.client.post(reverse("categorias:editar", args=[self.categoria.pk]),
                         {"cinturon": "negro", "division_peso": "hasta_70", "cupo_maximo": 16, "habilitada": "on"})
        self.categoria.refresh_from_db()
        self.assertEqual(self.categoria.cinturon, "blanco")

    def test_eliminar_sin_inscripciones(self):
        self.client.post(reverse("categorias:eliminar", args=[self.categoria.pk]))
        self.assertFalse(Categoria.objects.filter(pk=self.categoria.pk).exists())
        self.assertTrue(RegistroAuditoria.objects.filter(accion="eliminar", modelo="categorias.Categoria").exists())

    def test_eliminar_con_inscripciones_se_bloquea(self):
        self.inscribir()
        r = self.client.post(reverse("categorias:eliminar", args=[self.categoria.pk]), follow=True)
        self.assertTrue(Categoria.objects.filter(pk=self.categoria.pk).exists())
        self.assertContains(r, "No se puede eliminar")
        self.assertFalse(RegistroAuditoria.objects.filter(accion="eliminar").exists())

    def test_crear_categoria_y_evitar_duplicadas(self):
        self.client.post(reverse("categorias:eliminar", args=[self.categoria.pk]))
        url = reverse("categorias:nueva", args=[self.torneo.pk])
        datos = {"cinturon": "blanco", "division_peso": "hasta_70", "cupo_maximo": 10, "habilitada": "on"}
        self.client.post(url, datos)
        self.assertEqual(Categoria.objects.filter(torneo=self.torneo, cinturon="blanco", division_peso="hasta_70").count(), 1)
        r = self.client.post(url, datos)
        self.assertContains(r, "ya tiene una categoría")

    def test_organizador_ajeno_no_puede_modificar(self):
        intruso = User.objects.create_user("intruso", password="x")
        Organizador.objects.create(usuario=intruso, academia=self.otra, dni="9",
                                   fecha_nacimiento="1990-01-01", estado=Organizador.HABILITADO)
        self.client.force_login(intruso)
        self.assertEqual(self.client.post(reverse("categorias:alternar", args=[self.categoria.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("categorias:listado", args=[self.torneo.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("categorias:eliminar", args=[self.categoria.pk])).status_code, 404)
