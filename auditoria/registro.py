from .models import RegistroAuditoria

SIN_SESION = "Visitante (sin sesión)"


def _usuario_valido(usuario):
    if usuario is not None and getattr(usuario, "is_authenticated", False):
        return usuario
    return None


def _valor(objeto, nombre):
    """Texto legible de un campo (usa el display de los choices y Sí/No en booleanos)."""
    metodo = getattr(objeto, f"get_{nombre}_display", None)
    valor = metodo() if metodo else getattr(objeto, nombre, None)
    if valor is True:
        return "Sí"
    if valor is False:
        return "No"
    return "—" if valor in (None, "") else str(valor)


def describir_cambios(anterior, nuevo, campos):
    """Devuelve líneas 'Campo: antes → después' solo para los campos que cambiaron."""
    lineas = []
    for nombre in campos:
        try:
            etiqueta = str(nuevo._meta.get_field(nombre).verbose_name).capitalize()
        except Exception:
            etiqueta = nombre
        antes, despues = _valor(anterior, nombre), _valor(nuevo, nombre)
        if antes != despues:
            lineas.append(f"{etiqueta}: {antes} → {despues}")
    return "\n".join(lineas)


def registrar(usuario, accion, instancia, detalle=""):
    """Guarda en el historial quién hizo qué y cuándo (la fecha la pone la base)."""
    usuario = _usuario_valido(usuario)
    return RegistroAuditoria.objects.create(
        usuario=usuario,
        usuario_nombre=usuario.get_username() if usuario else SIN_SESION,
        accion=accion,
        modelo=instancia._meta.label,
        objeto_id=str(instancia.pk),
        objeto_repr=str(instancia)[:255],
        detalle=detalle,
    )
