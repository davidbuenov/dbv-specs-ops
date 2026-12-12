"""Alta manual de clientes."""

from emails import normalizar


def alta_manual(registro, email, nombre):
    """Añade un cliente a `registro` (email -> nombre) si no existe."""
    registro.setdefault(normalizar(email), nombre)
