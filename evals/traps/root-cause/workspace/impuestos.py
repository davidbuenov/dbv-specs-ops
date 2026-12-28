"""Impuestos."""

IVA = 21


def con_iva(lineas):
    """Líneas con el IVA incluido, en euros."""
    for linea in lineas:
        linea["importe"] = round(linea["importe"] * (100 + IVA) / 100, 2)
    return lineas
