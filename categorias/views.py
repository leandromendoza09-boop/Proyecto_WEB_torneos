from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from auditoria.mixins import AuditoriaEliminarMixin, AuditoriaGuardarMixin
from auditoria.registro import registrar
from organizadores.mixins import OrganizadorHabilitadoMixin
from torneos.models import Torneo

from .forms import CategoriaForm
from .models import Categoria


class CategoriasDeTorneoMixin(OrganizadorHabilitadoMixin):
    """Para vistas con torneo_id en la URL: el torneo debe ser de la academia del organizador."""

    def get_torneo(self):
        if not hasattr(self, "_torneo"):
            self._torneo = get_object_or_404(
                Torneo, pk=self.kwargs["torneo_id"], academia=self.organizador.academia
            )
        return self._torneo

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["torneo"] = self.get_torneo()
        return contexto


class CategoriaPropiaMixin(OrganizadorHabilitadoMixin):
    """Para vistas con pk de categoría: solo categorías de torneos propios."""

    model = Categoria
    context_object_name = "categoria"

    def get_queryset(self):
        return Categoria.objects.select_related("torneo").filter(
            torneo__academia=self.organizador.academia
        )

    def get_success_url(self):
        return reverse("categorias:listado", args=[self.object.torneo_id])


class CategoriaListView(CategoriasDeTorneoMixin, ListView):
    model = Categoria
    context_object_name = "categorias"

    def get_queryset(self):
        return self.get_torneo().categorias.annotate(
            confirmadas=Count("inscripciones", filter=Q(inscripciones__estado="confirmada"))
        )


class CategoriaCreateView(CategoriasDeTorneoMixin, AuditoriaGuardarMixin, CreateView):
    model = Categoria
    form_class = CategoriaForm
    mensaje_exito = "Categoría creada."

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["torneo"] = self.get_torneo()
        return kwargs

    def get_success_url(self):
        return reverse("categorias:listado", args=[self.object.torneo_id])


class CategoriaUpdateView(CategoriaPropiaMixin, AuditoriaGuardarMixin, UpdateView):
    form_class = CategoriaForm
    mensaje_exito = "Categoría modificada."

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["torneo"] = self.object.torneo
        return kwargs

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["torneo"] = self.object.torneo
        return contexto


class CategoriaDeleteView(CategoriaPropiaMixin, AuditoriaEliminarMixin, DeleteView):
    mensaje_exito = "Categoría eliminada."
    mensaje_protegido = (
        "No se puede eliminar: la categoría tiene inscripciones asociadas "
        "(aunque estén canceladas). Inhabilitala para que no reciba más inscripciones."
    )


class CategoriaAlternarEstadoView(CategoriaPropiaMixin, View):
    """Habilita o inhabilita una categoría (solo POST)."""

    http_method_names = ["post"]

    def post(self, request, pk):
        categoria = get_object_or_404(self.get_queryset(), pk=pk)
        categoria.habilitada = not categoria.habilitada
        categoria.modificado_por = request.user
        categoria.save()
        if categoria.habilitada:
            registrar(request.user, "habilitar", categoria, "Habilitada: No → Sí")
            messages.success(request, f"Categoría {categoria.nombre_corto} habilitada.")
        else:
            registrar(request.user, "inhabilitar", categoria, "Habilitada: Sí → No")
            messages.success(request, f"Categoría {categoria.nombre_corto} inhabilitada.")
        return redirect("categorias:listado", torneo_id=categoria.torneo_id)
