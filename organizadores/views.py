from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import FormView, ListView, TemplateView

from auditoria.registro import registrar

from .forms import RegistroOrganizadorForm
from .models import Organizador


class RegistroOrganizadorView(FormView):
    """Alta pública: el organizador pide acceso y espera la habilitación."""

    template_name = "organizadores/registro.html"
    form_class = RegistroOrganizadorForm
    success_url = reverse_lazy("login")

    def form_valid(self, form):
        usuario = form.save()
        registrar(usuario, "crear", form.organizador, "Solicitud de alta de organizador.")
        messages.success(
            self.request,
            "Tu solicitud fue enviada. Un administrador la va a revisar; "
            "cuando te habiliten vas a poder administrar torneos.",
        )
        return super().form_valid(form)


class PanelOrganizadorView(LoginRequiredMixin, TemplateView):
    template_name = "organizadores/panel.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        organizador = (
            Organizador.objects.select_related("academia")
            .filter(usuario=self.request.user)
            .first()
        )
        contexto["organizador"] = organizador
        if organizador and organizador.esta_habilitado:
            contexto["torneos"] = organizador.academia.torneos.order_by("fecha_evento", "nombre")
        return contexto


class SolicitudesListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """Panel del administrador de plataforma: habilitar / inhabilitar organizadores."""

    model = Organizador
    permission_required = "organizadores.habilitar_organizador"
    template_name = "organizadores/organizador_list.html"
    context_object_name = "organizadores"
    paginate_by = 15

    def get_queryset(self):
        qs = super().get_queryset().select_related("usuario", "academia", "modificado_por")
        self.estado = self.request.GET.get("estado", "")
        if self.estado in dict(Organizador.ESTADOS):
            qs = qs.filter(estado=self.estado)
        return qs

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["estado_actual"] = self.estado
        contexto["estados"] = Organizador.ESTADOS
        contexto["pendientes"] = Organizador.objects.filter(estado=Organizador.PENDIENTE).count()
        return contexto


class CambiarEstadoOrganizadorView(LoginRequiredMixin, PermissionRequiredMixin, View):
    """Solo POST. Se instancia con nuevo_estado = HABILITADO o INHABILITADO."""

    permission_required = "organizadores.habilitar_organizador"
    http_method_names = ["post"]
    nuevo_estado = None

    def post(self, request, pk):
        organizador = get_object_or_404(Organizador, pk=pk)
        if organizador.estado != self.nuevo_estado:
            anterior = organizador.get_estado_display()
            organizador.estado = self.nuevo_estado
            organizador.modificado_por = request.user
            organizador.save()
            habilitando = self.nuevo_estado == Organizador.HABILITADO
            registrar(
                request.user,
                "habilitar" if habilitando else "inhabilitar",
                organizador,
                f"Estado: {anterior} → {organizador.get_estado_display()}",
            )
            messages.success(
                request,
                f"{organizador.usuario.get_username()} fue "
                f"{'habilitado' if habilitando else 'inhabilitado'}.",
            )
        return redirect("organizadores:solicitudes")
