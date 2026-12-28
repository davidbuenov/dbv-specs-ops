"""Pedidos de la tienda."""

ESTADOS = ("preparando", "enviado", "entregado")


def cambiar_estado(pedido: dict, estado: str) -> dict:
    """Copia del pedido con el estado nuevo."""
    if estado not in ESTADOS:
        raise ValueError(f"Estado desconocido: {estado}")
    return {**pedido, "estado": estado}
