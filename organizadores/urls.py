from django.urls import path

from . import views
from .models import Organizador

app_name = "organizadores"

urlpatterns = [
    path("registro/", views.RegistroOrganizadorView.as_view(), name="registro"),
    path("panel/", views.PanelOrganizadorView.as_view(), name="panel"),
    path("solicitudes/", views.SolicitudesListView.as_view(), name="solicitudes"),
    path(
        "<int:pk>/habilitar/",
        views.CambiarEstadoOrganizadorView.as_view(nuevo_estado=Organizador.HABILITADO),
        name="habilitar",
    ),
    path(
        "<int:pk>/inhabilitar/",
        views.CambiarEstadoOrganizadorView.as_view(nuevo_estado=Organizador.INHABILITADO),
        name="inhabilitar",
    ),
]
