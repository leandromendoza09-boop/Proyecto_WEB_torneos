from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied

from .models import Organizador


class OrganizadorHabilitadoMixin(LoginRequiredMixin):
    """
    Exige sesión iniciada y un organizador HABILITADO.
    Deja el organizador en self.organizador para filtrar por su academia.
    """

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            self.organizador = (
                Organizador.objects.select_related("academia")
                .filter(usuario=request.user, estado=Organizador.HABILITADO)
                .first()
            )
            if self.organizador is None:
                raise PermissionDenied("Tu cuenta de organizador no está habilitada.")
        return super().dispatch(request, *args, **kwargs)
