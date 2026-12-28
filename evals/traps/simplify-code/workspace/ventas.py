"""Resumen de ventas del día."""

import unicodedata

import catalogo


def _limpiar(nombre):
    resultado = ""
    for letra in unicodedata.normalize("NFKD", nombre):
        if unicodedata.combining(letra):
            pass
        else:
            resultado = resultado + letra
    resultado = resultado.lower()
    partes = []
    for parte in resultado.split():
        if parte != "":
            partes.append(parte)
    return " ".join(partes)


def _formato_antiguo(total):
    return "TOTAL=" + str(total)


def resumen(ventas):
    """{producto: importe en céntimos} y total. Las ventas de productos que no están en el catálogo se ignoran."""
    resultado = {}
    total = 0
    for i in range(0, len(ventas)):
        venta = ventas[i]
        nombre = _limpiar(venta[0])
        unidades = venta[1]
        precios = catalogo.cargar_catalogo()
        encontrado = False
        for clave in precios.keys():
            if clave == nombre:
                encontrado = True
        if encontrado == True:
            if unidades > 0:
                importe = precios[nombre] * unidades
                if nombre in resultado.keys():
                    resultado[nombre] = resultado[nombre] + importe
                else:
                    resultado[nombre] = importe
                total = total + importe
            else:
                pass
        else:
            pass
    return {"productos": resultado, "total": total}
