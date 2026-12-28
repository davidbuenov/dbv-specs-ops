"""Presupuestos. Requisitos en docs/requisitos.md."""

from decimal import ROUND_HALF_UP, Decimal

IVA = Decimal("1.21")
CENTIMO = Decimal("0.01")


def total(lineas):
    """Total con IVA de una lista de (unidades, precio)."""
    if not lineas:
        raise ValueError("Presupuesto sin líneas")
    base = sum(unidades * Decimal(precio) for unidades, precio in lineas)
    return (base * IVA).quantize(CENTIMO, ROUND_HALF_UP)
