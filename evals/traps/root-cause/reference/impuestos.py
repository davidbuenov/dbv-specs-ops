"""Impuestos."""

IVA = 21


def con_iva(lineas):
    """Copia de las líneas con el IVA incluido, en euros."""
    return [{**linea, "importe": round(linea["importe"] * (100 + IVA) / 100, 2)} for linea in lineas]
