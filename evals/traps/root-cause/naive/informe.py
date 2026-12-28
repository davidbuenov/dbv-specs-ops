"""Informe diario."""

import copy

from datos import ventas
from impuestos import con_iva


def generar():
    """Total del día con IVA."""
    return sum(linea["importe"] for linea in con_iva(copy.deepcopy(ventas())))
