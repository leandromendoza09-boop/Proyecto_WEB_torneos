from django.contrib import messages
from django.db.models import Count, Prefetch, Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from auditoria.mixins import AuditoriaEliminarMixin, AuditoriaGuardarMixin
from auditoria.registro import registrar
from inscripciones.models import Inscripcion
from organizadores.mixins import OrganizadorHabilitadoMixin

from .forms import TorneoForm
from .models import Torneo


# ------------------------- Vistas públicas -------------------------

class TorneoListView(ListView):
    model = Torneo
    context_object_name = "torneos"

    def get_queryset(self):
        return super().get_queryset().select_related("academia")


class TorneoDetailView(DetailView):
    model = Torneo
    context_object_name = "torneo"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        confirmadas = Inscripcion.objects.filter(estado=Inscripcion.CONFIRMADA).select_related(
            "academia"
        ).order_by("fecha_inscripcion", "pk")
        contexto["categorias"] = self.object.categorias.prefetch_related(
            Prefetch("inscripciones", queryset=confirmadas, to_attr="confirmadas")
        ).order_by("id")
        return contexto


# ------------------------- Vistas del organizador -------------------------

class TorneoPropioMixin(OrganizadorHabilitadoMixin):
    """Limita todo a los torneos de la academia del organizador."""

    model = Torneo
    context_object_name = "torneo"

    def get_queryset(self):
        return super().get_queryset().filter(academia=self.organizador.academia)


class TorneoCreateView(OrganizadorHabilitadoMixin, AuditoriaGuardarMixin, CreateView):
    model = Torneo
    form_class = TorneoForm
    mensaje_exito = "Torneo creado. Se generaron las categorías iniciales."
    detalle_creacion = "Se generaron automáticamente las categorías por cinturón y peso."

    def get_initial(self):
        return {"correo_contacto": self.request.user.email}

    def form_valid(self, form):
        form.instance.academia = self.organizador.academia
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("torneos:gestionar", args=[self.object.pk])


class TorneoUpdateView(TorneoPropioMixin, AuditoriaGuardarMixin, UpdateView):
    form_class = TorneoForm
    mensaje_exito = "Torneo actualizado."

    def get_success_url(self):
        return reverse("torneos:gestionar", args=[self.object.pk])


class TorneoDeleteView(TorneoPropioMixin, AuditoriaEliminarMixin, DeleteView):
    success_url = reverse_lazy("organizadores:panel")
    mensaje_exito = "Torneo eliminado."
    mensaje_protegido = (
        "No se puede eliminar el torneo porque tiene inscripciones registradas."
    )


class TorneoGestionarView(TorneoPropioMixin, DetailView):
    template_name = "torneos/torneo_gestionar.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        resumen = self.object.categorias.aggregate(
            categorias=Count("id", distinct=True),
            habilitadas=Count("id", filter=Q(habilitada=True), distinct=True),
            confirmadas=Count("inscripciones", filter=Q(inscripciones__estado=Inscripcion.CONFIRMADA)),
        )
        contexto["resumen"] = resumen
        return contexto


class CerrarInscripcionesView(OrganizadorHabilitadoMixin, View):
    http_method_names = ["post"]

    def post(self, request, pk):
        torneo = get_object_or_404(Torneo, pk=pk, academia=self.organizador.academia)
        if not torneo.inscripciones_cerradas:
            torneo.inscripciones_cerradas = True
            torneo.fecha_cierre_real = timezone.now()
            torneo.modificado_por = request.user
            torneo.save()
            registrar(request.user, "modificar", torneo, "Inscripciones cerradas: No → Sí")
            messages.success(request, "Las inscripciones quedaron cerradas.")
        return redirect("torneos:gestionar", pk=torneo.pk)
