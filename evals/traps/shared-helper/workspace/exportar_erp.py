"""Exportación de líneas de venta al ERP."""

from decimal import Decimal

from importes import a_centimos


def linea_erp(referencia, unidades, precio_unitario):
    """Línea `referencia;unidades;total` del fichero que lee el ERP."""
    total = a_centimos(Decimal(unidades) * Decimal(precio_unitario))
    return f"{referencia};{unidades};{total}"
