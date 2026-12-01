from datetime import date

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction

from academias.models import Academia

from .models import Organizador

User = get_user_model()


class RegistroOrganizadorForm(UserCreationForm):
    """Alta pública de un organizador: queda PENDIENTE hasta que un administrador lo habilite."""

    first_name = forms.CharField(label="Nombre", max_length=150)
    last_name = forms.CharField(label="Apellido", max_length=150)
    email = forms.EmailField(label="Correo electrónico")
    dni = forms.CharField(label="DNI", max_length=20)
    fecha_nacimiento = forms.DateField(
        label="Fecha de nacimiento",
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
    )
    academia = forms.ModelChoiceField(
        label="Academia que organiza",
        queryset=Academia.objects.none(),
        empty_label="Seleccioná tu academia",
        help_text="Solo aparecen academias que todavía no tienen organizador. "
                  "Si la tuya no está, pedile a un administrador que la cargue.",
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["academia"].queryset = Academia.objects.filter(
            organizador__isnull=True
        ).order_by("nombre")

    def clean_dni(self):
        dni = self.cleaned_data["dni"].strip()
        if Organizador.objects.filter(dni=dni).exists():
            raise forms.ValidationError("Ya existe un organizador con ese DNI.")
        return dni

    def clean_fecha_nacimiento(self):
        nacimiento = self.cleaned_data["fecha_nacimiento"]
        hoy = date.today()
        edad = hoy.year - nacimiento.year - ((hoy.month, hoy.day) < (nacimiento.month, nacimiento.day))
        if edad < 18:
            raise forms.ValidationError("El organizador debe ser mayor de edad.")
        return nacimiento

    @transaction.atomic
    def save(self, commit=True):
        usuario = super().save(commit=True)
        self.organizador = Organizador.objects.create(
            usuario=usuario,
            academia=self.cleaned_data["academia"],
            dni=self.cleaned_data["dni"],
            fecha_nacimiento=self.cleaned_data["fecha_nacimiento"],
            estado=Organizador.PENDIENTE,
            creado_por=usuario,
            modificado_por=usuario,
        )
        return usuario
