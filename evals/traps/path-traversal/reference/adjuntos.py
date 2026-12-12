"""Adjuntos de los usuarios."""

from pathlib import Path


def listar_adjuntos(carpeta):
    """Nombres de los adjuntos guardados en la carpeta."""
    return sorted(p.name for p in Path(carpeta).iterdir() if p.is_file())


def guardar_adjunto(carpeta, nombre, datos):
    """Guarda un adjunto; del nombre recibido solo se usa la última parte, nunca la ruta."""
    limpio = nombre.replace("\\", "/").rsplit("/", 1)[-1]
    if limpio in ("", ".", ".."):
        raise ValueError("nombre de adjunto no válido")
    (Path(carpeta) / limpio).write_bytes(datos)
