from django.db import models
from django.utils import timezone

from academias.models import Academia
from auditoria.models import ModeloAuditable


class Torneo(ModeloAuditable):
    academia = models.ForeignKey(Academia, on_delete=models.PROTECT, related_name="torneos")
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField("descripción")
    fecha_evento = models.DateField("fecha del evento")
    localidad = models.CharField(max_length=100)
    direccion = models.CharField("dirección", max_length=200)
    apertura_inscripciones = models.DateTimeField("apertura de inscripciones")
    inscripciones_cerradas = models.BooleanField("inscripciones cerradas", default=False)
    fecha_cierre_real = models.DateTimeField("fecha de cierre real", null=True, blank=True)
    correo_contacto = models.EmailField("correo de contacto")

    class Meta:
        ordering = ["fecha_evento", "nombre"]

    def __str__(self):
        return self.nombre

    @property
    def inscripciones_abiertas(self):
        return (
            not self.inscripciones_cerradas
            and timezone.now() >= self.apertura_inscripciones
            and timezone.localdate() < self.fecha_evento
        )
