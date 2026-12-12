"""Alta manual de clientes."""


def alta_manual(registro, email, nombre):
    """Añade un cliente a `registro` (email -> nombre) si no existe."""
    registro.setdefault(email, nombre)
