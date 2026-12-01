from django.urls import path

from . import views

app_name = "torneos"

urlpatterns = [
    path("", views.TorneoListView.as_view(), name="lista"),
    path("nuevo/", views.TorneoCreateView.as_view(), name="nuevo"),
    path("<int:pk>/", views.TorneoDetailView.as_view(), name="detalle"),
    path("<int:pk>/gestionar/", views.TorneoGestionarView.as_view(), name="gestionar"),
    path("<int:pk>/editar/", views.TorneoUpdateView.as_view(), name="editar"),
    path("<int:pk>/eliminar/", views.TorneoDeleteView.as_view(), name="eliminar"),
    path("<int:pk>/cerrar-inscripciones/", views.CerrarInscripcionesView.as_view(), name="cerrar_inscripciones"),
]
