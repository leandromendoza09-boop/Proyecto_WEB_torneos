import uuid
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from academias.models import Academia
from auditoria.models import ModeloAuditable
from categorias.models import Categoria


class Inscripcion(ModeloAuditable):
    CONFIRMADA = "confirmada"
    CANCELADA = "cancelada"
    ESTADOS = [
        (CONFIRMADA, "Confirmada"),
        (CANCELADA, "Cancelada"),
    ]

    codigo_consulta = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="inscripciones")
    academia = models.ForeignKey(Academia, on_delete=models.PROTECT, related_name="inscripciones")
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    dni = models.CharField("DNI", max_length=20)
    fecha_nacimiento = models.DateField("fecha de nacimiento")
    peso = models.DecimalField(
        "peso (kg)", max_digits=6, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    profesor_a_cargo = models.CharField("profesor a cargo", max_length=150)
    correo = models.EmailField()
    fecha_inscripcion = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=10, choices=ESTADOS, default=CONFIRMADA)

    class Meta:
        ordering = ["fecha_inscripcion", "pk"]
        verbose_name = "inscripción"
        verbose_name_plural = "inscripciones"

    def __str__(self):
        return f"{self.apellido}, {self.nombre} - {self.categoria}"

    def clean(self):
        super().clean()

        if not self.categoria_id:
            return

        categoria = self.categoria
        torneo = categoria.torneo

        if self._state.adding:
            if torneo.inscripciones_cerradas:
                raise ValidationError("Las inscripciones de este torneo están cerradas.")
            if timezone.now() < torneo.apertura_inscripciones:
                raise ValidationError("Las inscripciones de este torneo todavía no abrieron.")
            if timezone.localdate() >= torneo.fecha_evento:
                raise ValidationError("Ya no se permiten inscripciones para este evento.")
            if not categoria.habilitada:
                raise ValidationError({"categoria": "Esa categoría no está habilitada."})

        if self.peso is not None:
            division_correcta = "hasta_70" if self.peso <= 70 else "mas_70"
            if categoria.division_peso != division_correcta:
                raise ValidationError({
                    "categoria": "La categoría elegida no coincide con el peso declarado."
                })

        if not self.fecha_nacimiento:
            return

        fecha_evento = torneo.fecha_evento
        nacimiento = self.fecha_nacimiento
        edad = fecha_evento.year - nacimiento.year
        if (fecha_evento.month, fecha_evento.day) < (nacimiento.month, nacimiento.day):
            edad -= 1
        if edad < 18 or edad > 30:
            raise ValidationError({
                "fecha_nacimiento": "El competidor debe tener entre 18 y 30 años inclusive el día del torneo."
            })

        if self.estado == self.CONFIRMADA:
            duplicada = Inscripcion.objects.filter(
                dni=self.dni, categoria__torneo=torneo, estado=self.CONFIRMADA,
            ).exclude(pk=self.pk).exists()
            if duplicada:
                raise ValidationError({
                    "dni": "Ya existe una inscripción confirmada con este DNI en el torneo."
                })

            cantidad = Inscripcion.objects.filter(
                categoria=categoria, estado=self.CONFIRMADA,
            ).exclude(pk=self.pk).count()
            if cantidad >= categoria.cupo_maximo:
                raise ValidationError({"categoria": "La categoría ya tiene el cupo completo."})
