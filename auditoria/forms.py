from django import forms

from .models import RegistroAuditoria


class FiltroAuditoriaForm(forms.Form):
    usuario = forms.CharField(label="Usuario", required=False)
    accion = forms.ChoiceField(label="Acción", required=False,
                               choices=[("", "Todas")] + RegistroAuditoria.ACCIONES)
    modelo = forms.ChoiceField(label="Tabla", required=False)
    desde = forms.DateField(label="Desde", required=False,
                            widget=forms.DateInput(attrs={"type": "date"}))
    hasta = forms.DateField(label="Hasta", required=False,
                            widget=forms.DateInput(attrs={"type": "date"}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        modelos = RegistroAuditoria.objects.order_by().values_list("modelo", flat=True).distinct()
        self.fields["modelo"].choices = [("", "Todas")] + [(m, m) for m in sorted(modelos)]
