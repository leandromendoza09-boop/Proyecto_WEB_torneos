from django.contrib import admin

from auditoria.mixins import AuditableAdmin

from .models import Organizador


@admin.register(Organizador)
class OrganizadorAdmin(AuditableAdmin):
    list_display = ("usuario", "academia", "dni", "estado", "modificado_por", "modificado_en")
    list_filter = ("estado",)
    search_fields = ("usuario__username", "dni", "academia__nombre")
