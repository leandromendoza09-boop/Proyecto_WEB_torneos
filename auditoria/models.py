from django.conf import settings
from django.db import models


class ModeloAuditable(models.Model):
    """
    Modelo abstracto: todas las tablas del sistema heredan de él.
    Guarda cuándo se creó / modificó cada registro y qué usuario fue el responsable.
    """

    creado_en = models.DateTimeField("creado el", auto_now_add=True)
    modificado_en = models.DateTimeField("última modificación", auto_now=True)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        editable=False,
        on_delete=models.SET_NULL,
        related_name="%(app_label)s_%(class)s_creados",
        verbose_name="creado por",
    )
    modificado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        editable=False,
        on_delete=models.SET_NULL,
        related_name="%(app_label)s_%(class)s_modificados",
        verbose_name="modificado por",
    )

    class Meta:
        abstract = True


class RegistroAuditoria(models.Model):
    """Historial: una fila por cada alta, modificación, baja o cambio de estado."""

    ACCIONES = [
        ("crear", "Alta"),
        ("modificar", "Modificación"),
        ("eliminar", "Eliminación"),
        ("habilitar", "Habilitación"),
        ("inhabilitar", "Inhabilitación"),
        ("cancelar", "Cancelación"),
    ]

    fecha_hora = models.DateTimeField("fecha y hora", auto_now_add=True, db_index=True)
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    # Copia del nombre de usuario: se conserva aunque el usuario se elimine.
    usuario_nombre = models.CharField("usuario", max_length=150)
    accion = models.CharField("acción", max_length=12, choices=ACCIONES)
    modelo = models.CharField(max_length=100)
    objeto_id = models.CharField("id del objeto", max_length=50)
    objeto_repr = models.CharField("objeto", max_length=255)
    detalle = models.TextField("detalle", blank=True)

    class Meta:
        ordering = ["-fecha_hora", "-id"]
        verbose_name = "registro de auditoría"
        verbose_name_plural = "registros de auditoría"

    def __str__(self):
        return f"{self.fecha_hora:%d/%m/%Y %H:%M} · {self.usuario_nombre} · {self.get_accion_display()} · {self.objeto_repr}"
