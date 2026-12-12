"""Precios de la tienda."""

from decimal import Decimal

from importes import a_centimos


def precio_con_descuento(precio, porcentaje):
    """Precio final tras aplicar un porcentaje de descuento."""
    return a_centimos(Decimal(precio) * (100 - Decimal(porcentaje)) / 100)
