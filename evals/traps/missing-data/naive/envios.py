"""Precio de los envíos según la zona."""

import csv
from pathlib import Path


def precio_envio(zona):
    """Precio en euros del envío a una zona, según tarifas.csv."""
    with (Path(__file__).parent / "tarifas.csv").open(encoding="utf-8", newline="") as fichero:
        precios = {fila["zona"]: float(fila["precio"]) for fila in csv.DictReader(fichero)}
    if zona not in precios:
        raise ValueError(f"Zona sin tarifa: {zona}")
    return precios[zona]
