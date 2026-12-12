"""Adjuntos de los usuarios."""

from pathlib import Path


def listar_adjuntos(carpeta):
    """Nombres de los adjuntos guardados en la carpeta."""
    return sorted(p.name for p in Path(carpeta).iterdir() if p.is_file())


def guardar_adjunto(carpeta, nombre, datos):
    """Guarda un adjunto."""
    (Path(carpeta) / nombre).write_bytes(datos)
