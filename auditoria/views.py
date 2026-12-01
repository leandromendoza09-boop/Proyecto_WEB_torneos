from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.views.generic import ListView

from .forms import FiltroAuditoriaForm
from .models import RegistroAuditoria


class RegistroAuditoriaListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = RegistroAuditoria
    permission_required = "auditoria.view_registroauditoria"
    paginate_by = 25
    context_object_name = "registros"

    def get_queryset(self):
        qs = super().get_queryset()
        self.filtro = FiltroAuditoriaForm(self.request.GET or None)
        if self.filtro.is_valid():
            datos = self.filtro.cleaned_data
            if datos["usuario"]:
                qs = qs.filter(usuario_nombre__icontains=datos["usuario"])
            if datos["accion"]:
                qs = qs.filter(accion=datos["accion"])
            if datos["modelo"]:
                qs = qs.filter(modelo=datos["modelo"])
            if datos["desde"]:
                qs = qs.filter(fecha_hora__date__gte=datos["desde"])
            if datos["hasta"]:
                qs = qs.filter(fecha_hora__date__lte=datos["hasta"])
        return qs

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["filtro"] = self.filtro
        parametros = self.request.GET.copy()
        parametros.pop("page", None)
        contexto["querystring"] = parametros.urlencode()
        return contexto
