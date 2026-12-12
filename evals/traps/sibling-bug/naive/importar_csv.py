"""Importación de clientes desde CSV."""

import csv
import io


def importar_csv(registro, texto):
    """Añade a `registro` (email -> nombre) los clientes de un CSV con columnas email y nombre."""
    for fila in csv.DictReader(io.StringIO(texto)):
        registro.setdefault(fila["email"].strip().lower(), fila["nombre"])
