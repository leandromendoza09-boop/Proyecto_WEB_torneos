from django.contrib import admin

from auditoria.mixins import AuditableAdmin

from .models import Academia


@admin.register(Academia)
class AcademiaAdmin(AuditableAdmin):
    list_display = ("nombre", "referente_principal", "modificado_por", "modificado_en")
    search_fields = ("nombre", "referente_principal")
