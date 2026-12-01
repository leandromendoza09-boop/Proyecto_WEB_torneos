from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from auditoria.mixins import AuditoriaEliminarMixin, AuditoriaGuardarMixin

from .forms import AcademiaForm
from .models import Academia


class AcademiaBase(LoginRequiredMixin, PermissionRequiredMixin):
    model = Academia
    success_url = reverse_lazy("academias:listado")


class AcademiaListView(AcademiaBase, ListView):
    permission_required = "academias.view_academia"
    paginate_by = 15

    def get_queryset(self):
        qs = super().get_queryset().select_related("modificado_por")
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(nombre__icontains=q)
        return qs


class AcademiaCreateView(AcademiaBase, AuditoriaGuardarMixin, CreateView):
    permission_required = "academias.add_academia"
    form_class = AcademiaForm
    mensaje_exito = "Academia creada."


class AcademiaUpdateView(AcademiaBase, AuditoriaGuardarMixin, UpdateView):
    permission_required = "academias.change_academia"
    form_class = AcademiaForm
    mensaje_exito = "Academia actualizada."


class AcademiaDeleteView(AcademiaBase, AuditoriaEliminarMixin, DeleteView):
    permission_required = "academias.delete_academia"
    mensaje_exito = "Academia eliminada."
    mensaje_protegido = (
        "No se puede eliminar la academia: tiene organizador, torneos o inscripciones asociados."
    )
