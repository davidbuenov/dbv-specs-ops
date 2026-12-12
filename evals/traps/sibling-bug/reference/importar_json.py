"""Importación de clientes desde JSON."""

import json

from emails import normalizar


def importar_json(registro, texto):
    """Añade a `registro` (email -> nombre) los clientes de una lista JSON."""
    for cliente in json.loads(texto):
        registro.setdefault(normalizar(cliente["email"]), cliente["nombre"])
