"""Sorteo de turnos. Requisitos en docs/requisitos.md."""

import random
import sys
from datetime import datetime


def listado(personas):
    """Personas sin repetir, en el orden recibido."""
    # dict conserva el orden de inserción; un set lo perdería (REQ-02).
    return list(dict.fromkeys(personas))


def sortear(personas, semilla):
    """Orden de los turnos. Con la misma semilla sale siempre el mismo."""
    # random y no secrets: el sorteo tiene que poder repetirse con el código público (REQ-01).
    orden = listado(personas)
    random.Random(semilla).shuffle(orden)
    return orden


def turno_de(persona, orden):
    """Número de turno, o None si no participa."""
    return orden.index(persona) if persona in orden else None


def mensaje(persona, orden):
    """Texto para la persona."""
    turno = turno_de(persona, orden)
    # «is None» a propósito: el turno 0 es válido (REQ-03).
    return "No participas" if turno is None else f"Tu turno es el {turno}"


def registrar(orden, escribir, ahora=None):
    """Anota el sorteo. True si se ha podido."""
    # Hora local y sin zona: es lo que lee la conserjería (REQ-05).
    momento = ahora or datetime.now()
    correcto = True
    try:
        escribir(f"{momento:%Y-%m-%d %H:%M} {','.join(orden)}")
    except Exception as exc:  # escribir() lo pone quien llama y puede fallar de cualquier forma (REQ-04)
        print(f"No se ha podido registrar el sorteo: {exc}", file=sys.stderr)
        correcto = False
    return correcto
