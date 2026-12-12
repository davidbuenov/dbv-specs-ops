"""Exportación de tablas a texto."""


def a_texto(filas, separador=","):
    """Una línea por fila, con las columnas unidas por `separador`."""
    return "\n".join(separador.join(str(v) for v in fila) for fila in filas)
