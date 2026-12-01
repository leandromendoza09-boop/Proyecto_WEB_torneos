from django.conf import settings
from django.db import models

from academias.models import Academia
from auditoria.models import ModeloAuditable


class Organizador(ModeloAuditable):
    PENDIENTE = "pendiente"
    HABILITADO = "habilitado"
    INHABILITADO = "inhabilitado"
    ESTADOS = [
        (PENDIENTE, "Pendiente de revisión"),
        (HABILITADO, "Habilitado"),
        (INHABILITADO, "Inhabilitado"),
    ]

    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    academia = models.OneToOneField(Academia, on_delete=models.PROTECT)
    dni = models.CharField(max_length=20, unique=True)
    fecha_nacimiento = models.DateField("fecha de nacimiento")
    estado = models.CharField(max_length=12, choices=ESTADOS, default=PENDIENTE)

    class Meta:
        ordering = ["-creado_en"]
        verbose_name_plural = "organizadores"
        permissions = [
            ("habilitar_organizador", "Puede habilitar e inhabilitar organizadores"),
        ]

    def __str__(self):
        return f"{self.usuario.get_username()} - {self.academia.nombre}"

    @property
    def esta_habilitado(self):
        return self.estado == self.HABILITADO
