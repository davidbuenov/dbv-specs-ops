"""Cupones de descuento."""

from datetime import date


class CuponError(ValueError):
    """El cupón no se puede usar."""


class Cupon:
    """Cupón con importe y caducidad."""

    def __init__(self, codigo, importe, caduca):
        self.codigo = codigo
        self.importe = importe
        self.caduca = caduca
        self.usado = False


def aplicar(cupon, total, hoy=None):
    """Total después de aplicar el cupón."""
    if (hoy or date.today()) > cupon.caduca:
        raise CuponError("Cupón caducado")
    if cupon.usado:
        raise CuponError("Cupón ya usado")
    cupon.usado = True
    return max(0, total - cupon.importe)
