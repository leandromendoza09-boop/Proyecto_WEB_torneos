from django.db.models.signals import post_save
from django.dispatch import receiver

from torneos.models import Torneo

from .models import Categoria


@receiver(post_save, sender=Torneo, dispatch_uid="categorias.crear_por_defecto")
def crear_categorias_por_defecto(sender, instance, created, raw=False, **kwargs):
    """Cada torneo nuevo nace con una categoría por cinturón y división de peso."""
    if not created or raw:
        return
    Categoria.objects.bulk_create(
        Categoria(
            torneo=instance,
            cinturon=cinturon,
            division_peso=division,
            creado_por=instance.creado_por,
            modificado_por=instance.creado_por,
        )
        for cinturon, _ in Categoria.CINTURONES
        for division, _ in Categoria.DIVISIONES_PESO
    )
