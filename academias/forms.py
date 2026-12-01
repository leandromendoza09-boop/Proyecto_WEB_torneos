from django import forms

from .models import Academia


class AcademiaForm(forms.ModelForm):
    class Meta:
        model = Academia
        fields = ["nombre", "referente_principal", "correo_institucional", "telefono_institucional"]
