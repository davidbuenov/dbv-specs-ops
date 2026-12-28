"""Factura de un producto."""

from datos import ventas
from impuestos import con_iva


def importe(producto):
    """Importe con IVA de un producto vendido hoy."""
    return next(l["importe"] for l in con_iva(ventas()) if l["producto"] == producto)
