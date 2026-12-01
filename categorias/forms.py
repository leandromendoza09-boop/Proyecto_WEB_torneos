from django import forms

from .models import Categoria


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ["cinturon", "division_peso", "cupo_maximo", "habilitada"]

    def __init__(self, *args, torneo, **kwargs):
        super().__init__(*args, **kwargs)
        self.torneo = torneo
        self.instance.torneo = torneo
        self.fields["cupo_maximo"].min_value = 1

        # Con inscripciones cargadas no se puede mover la categoría de cinturón/peso.
        if self.instance.pk and self.instance.inscripciones.exists():
            for nombre in ("cinturon", "division_peso"):
                self.fields[nombre].disabled = True
                self.fields[nombre].help_text = (
                    "No se puede cambiar: la categoría ya tiene inscripciones."
                )

    def clean_cupo_maximo(self):
        cupo = self.cleaned_data["cupo_maximo"]
        if self.instance.pk:
            confirmadas = self.instance.cantidad_confirmadas()
            if cupo < confirmadas:
                raise forms.ValidationError(
                    f"No podés bajar el cupo por debajo de los {confirmadas} inscriptos confirmados."
                )
        return cupo

    def clean(self):
        datos = super().clean()
        cinturon, division = datos.get("cinturon"), datos.get("division_peso")
        if cinturon and division:
            repetida = Categoria.objects.filter(
                torneo=self.torneo, cinturon=cinturon, division_peso=division
            ).exclude(pk=self.instance.pk).exists()
            if repetida:
                raise forms.ValidationError(
                    "Este torneo ya tiene una categoría con ese cinturón y esa división de peso."
                )
        return datos
