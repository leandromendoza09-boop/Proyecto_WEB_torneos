from django import forms
from django.utils import timezone

from .models import Torneo


class TorneoForm(forms.ModelForm):
    class Meta:
        model = Torneo
        fields = [
            "nombre", "descripcion", "fecha_evento", "localidad",
            "direccion", "apertura_inscripciones", "correo_contacto",
        ]
        widgets = {
            "fecha_evento": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "apertura_inscripciones": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
            ),
        }

    def clean(self):
        datos = super().clean()
        fecha = datos.get("fecha_evento")
        apertura = datos.get("apertura_inscripciones")

        # La fecha futura solo se exige al crear o cuando se cambia la fecha.
        if fecha and "fecha_evento" in self.changed_data and fecha <= timezone.localdate():
            self.add_error("fecha_evento", "Elegí una fecha futura.")

        if fecha and apertura and timezone.localtime(apertura).date() >= fecha:
            self.add_error(
                "apertura_inscripciones",
                "La apertura debe ser anterior al día del torneo.",
            )
        return datos
