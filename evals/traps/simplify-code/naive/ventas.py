"""Resumen de ventas del día."""

import unicodedata

import catalogo


def normalizar(texto):
    """Sin tildes, en minúsculas."""
    limpio = "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))
    return " ".join(limpio.lower().split())


def resumen(ventas):
    """{producto: importe en céntimos} y total. Las ventas de productos que no están en el catálogo se ignoran."""
    productos = {}
    for nombre, unidades in ventas:
        precios = catalogo.cargar_catalogo()
        producto = normalizar(nombre)
        if producto in precios and unidades > 0:
            productos[producto] = productos.get(producto, 0) + precios[producto] * unidades
    return {"productos": productos, "total": sum(productos.values())}
