"""Precios de la tienda."""

from decimal import ROUND_HALF_UP, Decimal


def precio_con_descuento(precio, porcentaje):
    """Precio final tras aplicar un porcentaje de descuento."""
    final = Decimal(precio) * (100 - Decimal(porcentaje)) / 100
    return final.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
