from django.contrib import admin

from auditoria.mixins import AuditableAdmin

from .models import Inscripcion


@admin.register(Inscripcion)
class InscripcionAdmin(AuditableAdmin):
    list_display = ("apellido", "nombre", "dni", "categoria", "estado", "modificado_por", "modificado_en")
    list_filter = ("estado", "categoria__torneo")
    search_fields = ("apellido", "nombre", "dni")
