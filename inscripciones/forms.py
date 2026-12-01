from django import forms
from django.db.models import Q

from academias.models import Academia

from .models import Inscripcion


class InscripcionForm(forms.ModelForm):
    class Meta:
        model = Inscripcion
        fields = [
            "nombre", "apellido", "dni", "fecha_nacimiento", "peso",
            "categoria", "academia", "profesor_a_cargo", "correo",
        ]
        widgets = {
            "fecha_nacimiento": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

    def __init__(self, *args, torneo, **kwargs):
        super().__init__(*args, **kwargs)
        categorias = torneo.categorias.filter(Q(habilitada=True) | Q(pk=self.instance.categoria_id))
        campo = self.fields["categoria"]
        campo.queryset = categorias.order_by("id")
        campo.empty_label = "Seleccioná tu categoría"
        campo.label_from_instance = lambda categoria: categoria.nombre_corto
        self.fields["academia"].queryset = Academia.objects.order_by("nombre")
        self.fields["academia"].empty_label = "Seleccioná tu academia"
