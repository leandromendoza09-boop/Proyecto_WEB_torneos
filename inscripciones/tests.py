from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from academias.models import Academia
from auditoria.models import RegistroAuditoria
from organizadores.models import Organizador
from torneos.models import Torneo

from .models import Inscripcion


class InscripcionTests(TestCase):
    def setUp(self):
        self.academia = Academia.objects.create(nombre="Norte", referente_principal="P")
        self.org = User.objects.create_user("org", password="x")
        Organizador.objects.create(usuario=self.org, academia=self.academia, dni="1",
                                   fecha_nacimiento="1990-01-01", estado=Organizador.HABILITADO)
        self.torneo = Torneo.objects.create(
            academia=self.academia, nombre="Copa", descripcion="d",
            fecha_evento=timezone.localdate() + timedelta(days=30), localidad="L", direccion="D",
            apertura_inscripciones=timezone.now() - timedelta(days=1), correo_contacto="c@example.com",
        )
        self.categoria = self.torneo.categorias.get(cinturon="blanco", division_peso="hasta_70")
        self.url = reverse("inscripciones:nueva", args=[self.torneo.pk])

    def datos(self, **extra):
        datos = {"nombre": "Juan", "apellido": "Ruiz", "dni": "40111222", "fecha_nacimiento": "2000-01-01",
                 "peso": "68.5", "categoria": self.categoria.pk, "academia": self.academia.pk,
                 "profesor_a_cargo": "Prof", "correo": "j@example.com"}
        datos.update(extra)
        return datos

    def test_inscripcion_publica_ok_y_auditada_sin_usuario(self):
        r = self.client.post(self.url, self.datos())
        inscripcion = Inscripcion.objects.get()
        self.assertRedirects(r, reverse("inscripciones:consultar", args=[inscripcion.codigo_consulta]))
        self.assertIsNone(inscripcion.creado_por)
        self.assertTrue(RegistroAuditoria.objects.filter(modelo="inscripciones.Inscripcion", usuario__isnull=True).exists())
        self.assertContains(self.client.get(r.url), "Confirmada")

    def test_peso_no_coincide_con_categoria(self):
        r = self.client.post(self.url, self.datos(peso="80"))
        self.assertContains(r, "no coincide con el peso")
        self.assertFalse(Inscripcion.objects.exists())

    def test_edad_fuera_de_rango(self):
        r = self.client.post(self.url, self.datos(fecha_nacimiento="2015-01-01"))
        self.assertContains(r, "entre 18 y 30")

    def test_categoria_inhabilitada_no_se_ofrece_ni_se_acepta(self):
        self.categoria.habilitada = False
        self.categoria.save()
        r = self.client.get(self.url)
        self.assertNotIn(self.categoria, r.context["form"].fields["categoria"].queryset)
        self.client.post(self.url, self.datos())
        self.assertFalse(Inscripcion.objects.exists())

    def test_dni_duplicado_y_cupo(self):
        self.client.post(self.url, self.datos())
        r = self.client.post(self.url, self.datos())
        self.assertContains(r, "Ya existe una inscripción confirmada")
        self.categoria.cupo_maximo = 1
        self.categoria.save()
        r = self.client.post(self.url, self.datos(dni="40999888"))
        self.assertContains(r, "cupo completo")

    def test_torneo_cerrado_rechaza_inscripcion(self):
        self.torneo.inscripciones_cerradas = True
        self.torneo.save()
        r = self.client.post(self.url, self.datos())
        self.assertContains(r, "cerradas")
        self.assertFalse(Inscripcion.objects.exists())

    def test_organizador_edita_y_cancela(self):
        self.client.post(self.url, self.datos())
        inscripcion = Inscripcion.objects.get()
        self.client.force_login(self.org)
        self.client.post(reverse("inscripciones:editar", args=[inscripcion.pk]), self.datos(nombre="Juan Carlos"))
        inscripcion.refresh_from_db()
        self.assertEqual(inscripcion.nombre, "Juan Carlos")
        self.assertEqual(inscripcion.modificado_por, self.org)
        self.client.post(reverse("inscripciones:cancelar", args=[inscripcion.pk]))
        inscripcion.refresh_from_db()
        self.assertEqual(inscripcion.estado, "cancelada")
        self.assertTrue(RegistroAuditoria.objects.filter(accion="cancelar", usuario=self.org).exists())
        self.assertContains(self.client.get(reverse("inscripciones:listado", args=[self.torneo.pk])), "Ruiz")

    def test_no_se_edita_con_torneo_cerrado(self):
        self.client.post(self.url, self.datos())
        inscripcion = Inscripcion.objects.get()
        self.torneo.inscripciones_cerradas = True
        self.torneo.save()
        self.client.force_login(self.org)
        self.assertEqual(self.client.get(reverse("inscripciones:editar", args=[inscripcion.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("inscripciones:cancelar", args=[inscripcion.pk])).status_code, 403)
