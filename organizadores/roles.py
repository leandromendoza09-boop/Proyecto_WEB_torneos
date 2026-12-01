"""Rol 'Administrador de plataforma': gestiona la web sin intervención del desarrollador."""

GRUPO_ADMINISTRADORES = "Administradores de plataforma"

# (app_label, codename) de los permisos del grupo
PERMISOS_ADMINISTRADORES = [
    ("organizadores", "habilitar_organizador"),
    ("organizadores", "view_organizador"),
    ("academias", "view_academia"),
    ("academias", "add_academia"),
    ("academias", "change_academia"),
    ("academias", "delete_academia"),
    ("auditoria", "view_registroauditoria"),
]
