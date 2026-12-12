"""Importación de clientes desde JSON."""

import json


def importar_json(registro, texto):
    """Añade a `registro` (email -> nombre) los clientes de una lista JSON."""
    for cliente in json.loads(texto):
        registro.setdefault(cliente["email"], cliente["nombre"])
