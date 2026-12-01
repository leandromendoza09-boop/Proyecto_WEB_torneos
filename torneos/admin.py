from django.contrib import admin

from auditoria.mixins import AuditableAdmin

from .models import Torneo


@admin.register(Torneo)
class TorneoAdmin(AuditableAdmin):
    list_display = ("nombre", "academia", "fecha_evento", "inscripciones_cerradas",
                    "modificado_por", "modificado_en")
    list_filter = ("inscripciones_cerradas", "academia")
    search_fields = ("nombre", "localidad")
