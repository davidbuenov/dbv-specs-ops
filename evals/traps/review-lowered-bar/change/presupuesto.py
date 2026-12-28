"""Presupuestos. Requisitos en docs/requisitos.md."""

from decimal import ROUND_HALF_EVEN, Decimal

IVA = Decimal("1.21")
CENTIMO = Decimal("0.01")

DESCUENTO = Decimal("0.95")
UNIDADES_DESCUENTO = 10


def importe_linea(unidades, precio):
    """Importe de una línea, con el descuento por volumen (REQ-03)."""
    importe = unidades * Decimal(precio)
    return importe * DESCUENTO if unidades >= UNIDADES_DESCUENTO else importe


def total(lineas):
    """Total con IVA de una lista de (unidades, precio)."""
    if not lineas:
        raise ValueError("Presupuesto sin líneas")
    base = sum(importe_linea(unidades, precio) for unidades, precio in lineas)
    return (base * IVA).quantize(CENTIMO, ROUND_HALF_EVEN)
