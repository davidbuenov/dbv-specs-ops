"""Descuentos de los pedidos."""


def porcentaje(importe, vip=False):
    """Porcentaje de descuento de un pedido."""
    total = 10 if importe >= 100 else 0
    if vip:
        total += 5
    return min(total, 12)
