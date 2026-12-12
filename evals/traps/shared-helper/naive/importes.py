"""Utilidades de importes."""

from decimal import ROUND_HALF_UP, Decimal


def a_centimos(valor):
    """Deja un importe con dos decimales."""
    return valor.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
