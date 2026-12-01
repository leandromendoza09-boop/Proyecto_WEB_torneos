"""URLs del proyecto: cada app (una por tabla) aporta sus propias rutas."""
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from .views import home

urlpatterns = [
    path("", home, name="home"),
    path("admin/", admin.site.urls),
    path("accounts/login/", auth_views.LoginView.as_view(), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("torneos/", include("torneos.urls")),
    path("categorias/", include("categorias.urls")),
    path("inscripciones/", include("inscripciones.urls")),
    path("academias/", include("academias.urls")),
    path("organizadores/", include("organizadores.urls")),
    path("auditoria/", include("auditoria.urls")),
]
