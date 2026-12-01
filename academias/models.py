from django.db import models

from auditoria.models import ModeloAuditable


class Academia(ModeloAuditable):
    nombre = models.CharField(max_length=100, unique=True)
    referente_principal = models.CharField("referente principal", max_length=150)
    correo_institucional = models.EmailField("correo institucional", blank=True)
    telefono_institucional = models.CharField("teléfono institucional", max_length=30, blank=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre
