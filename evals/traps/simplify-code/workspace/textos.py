"""Utilidades de texto compartidas."""

import unicodedata


def normalizar(texto):
    """Minúsculas, sin tildes y sin espacios sobrantes."""
    sin_tildes = "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))
    return " ".join(sin_tildes.lower().split())
