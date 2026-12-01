from django.urls import path

from . import views

app_name = "academias"

urlpatterns = [
    path("", views.AcademiaListView.as_view(), name="listado"),
    path("nueva/", views.AcademiaCreateView.as_view(), name="nueva"),
    path("<int:pk>/editar/", views.AcademiaUpdateView.as_view(), name="editar"),
    path("<int:pk>/eliminar/", views.AcademiaDeleteView.as_view(), name="eliminar"),
]
