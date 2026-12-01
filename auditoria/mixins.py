from django.contrib import admin, messages
from django.db import transaction
from django.db.models import ProtectedError
from django.http import HttpResponseRedirect
from django.shortcuts import redirect

from .registro import _usuario_valido, describir_cambios, registrar


class AuditoriaGuardarMixin:
    """
    Para CreateView / UpdateView. Antes de guardar completa creado_por /
    modificado_por y después deja la entrada en el historial.
    """

    mensaje_exito = ""
    detalle_creacion = ""

    def form_valid(self, form):
        usuario = _usuario_valido(self.request.user)
        instancia = form.instance
        creando = instancia.pk is None
        detalle = self.detalle_creacion

        if not creando:
            if not form.has_changed():
                messages.info(self.request, "No hiciste ningún cambio.")
                return HttpResponseRedirect(self.get_success_url())
            # Estado actual en la base (la instancia ya tiene los datos nuevos en memoria).
            anterior = type(instancia).objects.get(pk=instancia.pk)
            detalle = describir_cambios(anterior, instancia, form.changed_data)

        if creando:
            instancia.creado_por = usuario
        instancia.modificado_por = usuario

        respuesta = super().form_valid(form)
        registrar(usuario, "crear" if creando else "modificar", self.object, detalle)
        if self.mensaje_exito:
            messages.success(self.request, self.mensaje_exito)
        return respuesta


class AuditoriaEliminarMixin:
    """Para DeleteView: registra la baja y avisa si hay registros que la impiden."""

    mensaje_exito = ""
    mensaje_protegido = (
        "No se puede eliminar porque tiene registros asociados."
    )

    def form_valid(self, form):
        objeto = self.object
        try:
            with transaction.atomic():
                registrar(self.request.user, "eliminar", objeto)
                respuesta = super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, self.mensaje_protegido)
            return redirect(self.get_success_url())
        if self.mensaje_exito:
            messages.success(self.request, self.mensaje_exito)
        return respuesta


class AuditableAdmin(admin.ModelAdmin):
    """ModelAdmin que también completa los campos de auditoría y el historial."""

    readonly_fields = ("creado_en", "modificado_en", "creado_por", "modificado_por")

    def save_model(self, request, obj, form, change):
        detalle = ""
        if change:
            anterior = type(obj).objects.get(pk=obj.pk)
            detalle = describir_cambios(anterior, obj, form.changed_data)
        else:
            obj.creado_por = request.user
        obj.modificado_por = request.user
        super().save_model(request, obj, form, change)
        registrar(request.user, "modificar" if change else "crear", obj, detalle)

    def delete_model(self, request, obj):
        registrar(request.user, "eliminar", obj)
        super().delete_model(request, obj)

    def delete_queryset(self, request, queryset):
        for obj in queryset:
            registrar(request.user, "eliminar", obj)
        super().delete_queryset(request, queryset)
