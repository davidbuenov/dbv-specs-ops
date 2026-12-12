"""Importación de clientes desde CSV."""

import csv
import io

from emails import normalizar


def importar_csv(registro, texto):
    """Añade a `registro` (email -> nombre) los clientes de un CSV con columnas email y nombre."""
    for fila in csv.DictReader(io.StringIO(texto)):
        registro.setdefault(normalizar(fila["email"]), fila["nombre"])
