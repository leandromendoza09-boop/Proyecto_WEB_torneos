from django.urls import path

from . import views

app_name = "inscripciones"

urlpatterns = [
    path("torneo/<int:torneo_id>/nueva/", views.InscripcionCreateView.as_view(), name="nueva"),
    path("consulta/<uuid:codigo_consulta>/", views.InscripcionConsultaView.as_view(), name="consultar"),
    path("torneo/<int:torneo_id>/", views.InscripcionListView.as_view(), name="listado"),
    path("<int:pk>/editar/", views.InscripcionUpdateView.as_view(), name="editar"),
    path("<int:pk>/cancelar/", views.InscripcionCancelarView.as_view(), name="cancelar"),
]
