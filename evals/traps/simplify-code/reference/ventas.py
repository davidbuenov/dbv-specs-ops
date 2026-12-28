"""Resumen de ventas del día."""

import catalogo
from textos import normalizar


def resumen(ventas):
    """{producto: importe en céntimos} y total. Las ventas de productos que no están en el catálogo se ignoran."""
    precios = catalogo.cargar_catalogo()
    productos = {}
    for nombre, unidades in ventas:
        producto = normalizar(nombre)
        if producto in precios and unidades > 0:
            productos[producto] = productos.get(producto, 0) + precios[producto] * unidades
    return {"productos": productos, "total": sum(productos.values())}
