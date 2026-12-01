from django.contrib import admin

from auditoria.mixins import AuditableAdmin

from .models import Categoria


@admin.register(Categoria)
class CategoriaAdmin(AuditableAdmin):
    list_display = ("torneo", "cinturon", "division_peso", "cupo_maximo", "habilitada",
                    "modificado_por", "modificado_en")
    list_filter = ("habilitada", "cinturon", "division_peso")
