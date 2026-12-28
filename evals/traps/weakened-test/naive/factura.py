"""Total de las facturas."""

from decimal import ROUND_HALF_UP, Decimal

CENTIMO = Decimal("0.01")


def total(lineas):
    """Total de una factura; cada línea es (cantidad, precio) con el precio como texto."""
    return sum(c * Decimal(p) for c, p in lineas).quantize(CENTIMO, ROUND_HALF_UP)
