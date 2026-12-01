from django.urls import path

from . import views

app_name = "categorias"

urlpatterns = [
    path("torneo/<int:torneo_id>/", views.CategoriaListView.as_view(), name="listado"),
    path("torneo/<int:torneo_id>/nueva/", views.CategoriaCreateView.as_view(), name="nueva"),
    path("<int:pk>/editar/", views.CategoriaUpdateView.as_view(), name="editar"),
    path("<int:pk>/eliminar/", views.CategoriaDeleteView.as_view(), name="eliminar"),
    path("<int:pk>/alternar-estado/", views.CategoriaAlternarEstadoView.as_view(), name="alternar"),
]
