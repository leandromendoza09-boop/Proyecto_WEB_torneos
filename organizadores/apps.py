from django.apps import AppConfig
from django.db.models.signals import post_migrate


def sincronizar_grupo_administradores(sender, using="default", **kwargs):
    """Crea (si falta) el grupo de administradores y le asigna sus permisos."""
    from django.contrib.auth.models import Group, Permission
    from django.db.models import Q

    from .roles import GRUPO_ADMINISTRADORES, PERMISOS_ADMINISTRADORES

    grupo, _ = Group.objects.using(using).get_or_create(name=GRUPO_ADMINISTRADORES)
    filtro = Q()
    for app_label, codename in PERMISOS_ADMINISTRADORES:
        filtro |= Q(content_type__app_label=app_label, codename=codename)
    grupo.permissions.add(*Permission.objects.using(using).filter(filtro))


class OrganizadoresConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "organizadores"

    def ready(self):
        post_migrate.connect(
            sincronizar_grupo_administradores,
            dispatch_uid="organizadores.sincronizar_grupo_administradores",
        )
