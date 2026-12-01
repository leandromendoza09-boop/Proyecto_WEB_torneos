from django.core.validators import MinValueValidator
from django.db import models

from auditoria.models import ModeloAuditable
from torneos.models import Torneo


class Categoria(ModeloAuditable):
    CINTURONES = [
        ("blanco", "Blanco"),
        ("azul", "Azul"),
        ("morado", "Morado"),
        ("marron", "Marrón"),
        ("negro", "Negro"),
    ]
    DIVISIONES_PESO = [
        ("hasta_70", "Hasta 70 kg"),
        ("mas_70", "Más de 70 kg"),
    ]

    torneo = models.ForeignKey(Torneo, on_delete=models.CASCADE, related_name="categorias")
    cinturon = models.CharField("cinturón", max_length=10, choices=CINTURONES)
    division_peso = models.CharField("división de peso", max_length=10, choices=DIVISIONES_PESO)
    cupo_maximo = models.PositiveIntegerField(
        "cupo máximo", default=16, validators=[MinValueValidator(1)]
    )
    habilitada = models.BooleanField(
        default=True,
        help_text="Si está inhabilitada no se puede elegir al inscribirse.",
    )

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["torneo", "cinturon", "division_peso"],
                name="categoria_unica_por_torneo",
            ),
        ]

    def __str__(self):
        return (
            f"{self.torneo.nombre} - {self.get_cinturon_display()} - "
            f"{self.get_division_peso_display()}"
        )

    @property
    def nombre_corto(self):
        return f"{self.get_cinturon_display()} — {self.get_division_peso_display()}"

    def cantidad_confirmadas(self):
        return self.inscripciones.filter(estado="confirmada").count()
