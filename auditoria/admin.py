from django.contrib import admin

from .models import RegistroAuditoria


@admin.register(RegistroAuditoria)
class RegistroAuditoriaAdmin(admin.ModelAdmin):
    """Solo lectura: el historial no se puede editar ni borrar desde el admin."""

    list_display = ("fecha_hora", "usuario_nombre", "accion", "modelo", "objeto_repr")
    list_filter = ("accion", "modelo")
    search_fields = ("usuario_nombre", "objeto_repr", "detalle")
    date_hierarchy = "fecha_hora"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
