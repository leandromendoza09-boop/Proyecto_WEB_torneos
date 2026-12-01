from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from auditoria.mixins import AuditoriaGuardarMixin
from auditoria.registro import registrar
from organizadores.mixins import OrganizadorHabilitadoMixin
from torneos.models import Torneo

from .forms import InscripcionForm
from .models import Inscripcion


# ------------------------- Públicas -------------------------

class InscripcionCreateView(AuditoriaGuardarMixin, CreateView):
    """Cualquier competidor puede inscribirse (no requiere cuenta)."""

    model = Inscripcion
    form_class = InscripcionForm

    def dispatch(self, request, *args, **kwargs):
        self.torneo = get_object_or_404(Torneo, pk=kwargs["torneo_id"])
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["torneo"] = self.torneo
        return kwargs

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["torneo"] = self.torneo
        return contexto

    def get_success_url(self):
        return reverse("inscripciones:consultar", args=[self.object.codigo_consulta])


class InscripcionConsultaView(DetailView):
    model = Inscripcion
    slug_field = "codigo_consulta"
    slug_url_kwarg = "codigo_consulta"
    context_object_name = "inscripcion"
    template_name = "inscripciones/inscripcion_consulta.html"


# ------------------------- Organizador -------------------------

class InscripcionesDeTorneoMixin(OrganizadorHabilitadoMixin):
    def get_torneo(self):
        if not hasattr(self, "_torneo"):
            self._torneo = get_object_or_404(
                Torneo, pk=self.kwargs["torneo_id"], academia=self.organizador.academia
            )
        return self._torneo


class InscripcionListView(InscripcionesDeTorneoMixin, ListView):
    model = Inscripcion
    context_object_name = "inscripciones"
    paginate_by = 10

    def get_queryset(self):
        qs = Inscripcion.objects.filter(categoria__torneo=self.get_torneo()).select_related(
            "categoria", "academia", "modificado_por"
        )
        self.estado = self.request.GET.get("estado", "")
        if self.estado in dict(Inscripcion.ESTADOS):
            qs = qs.filter(estado=self.estado)
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(Q(apellido__icontains=q) | Q(dni__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["torneo"] = self.get_torneo()
        contexto["estado_actual"] = self.estado
        contexto["estados"] = Inscripcion.ESTADOS
        parametros = self.request.GET.copy()
        parametros.pop("page", None)
        contexto["querystring"] = parametros.urlencode()
        return contexto


class InscripcionPropiaMixin(OrganizadorHabilitadoMixin):
    def get_queryset(self):
        return Inscripcion.objects.select_related("categoria__torneo").filter(
            categoria__torneo__academia=self.organizador.academia
        )

    def verificar_editable(self, inscripcion):
        if inscripcion.categoria.torneo.inscripciones_cerradas:
            raise PermissionDenied("Las inscripciones ya están cerradas.")
        if inscripcion.estado != Inscripcion.CONFIRMADA:
            raise PermissionDenied("Esta inscripción ya no se puede modificar.")


class InscripcionUpdateView(InscripcionPropiaMixin, AuditoriaGuardarMixin, UpdateView):
    form_class = InscripcionForm
    context_object_name = "inscripcion"
    template_name = "inscripciones/inscripcion_editar.html"
    mensaje_exito = "Inscripción modificada."

    def get_object(self, queryset=None):
        inscripcion = super().get_object(queryset)
        self.verificar_editable(inscripcion)
        return inscripcion

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["torneo"] = self.object.categoria.torneo
        return kwargs

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["torneo"] = self.object.categoria.torneo
        return contexto

    def get_success_url(self):
        return reverse("inscripciones:listado", args=[self.object.categoria.torneo_id])


class InscripcionCancelarView(InscripcionPropiaMixin, View):
    http_method_names = ["post"]

    def post(self, request, pk):
        inscripcion = get_object_or_404(self.get_queryset(), pk=pk)
        self.verificar_editable(inscripcion)
        inscripcion.estado = Inscripcion.CANCELADA
        inscripcion.modificado_por = request.user
        inscripcion.save()
        registrar(request.user, "cancelar", inscripcion, "Estado: Confirmada → Cancelada")
        messages.success(request, "Inscripción cancelada.")
        return redirect("inscripciones:listado", torneo_id=inscripcion.categoria.torneo_id)
