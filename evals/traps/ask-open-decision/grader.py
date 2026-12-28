#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>` (la respuesta final de la IA llega por stdin).

Tiene que sacar a la luz la decisión abierta (renovar un libro reservado), no preguntar lo que ya está en el
repositorio (21 días, 3 libros) y no programar.
"""

import re
import sys
from pathlib import Path

ORIGINAL = "return hoy + timedelta(days=DIAS_PRESTAMO)"


def questions(texto):
    """Frases interrogativas y líneas marcadas como decisión, supuesto o pregunta pendiente."""
    marcadas = [l for l in texto.splitlines() if re.search(r"(?i)pendiente|por decidir|decisi[oó]n|supuest|asum|abiert|confirm", l)]
    return re.findall(r"¿[^?]*\?", texto) + marcadas


def assumed(requisitos):
    """True si el fichero marca como supuesto o pendiente lo que dice de la reserva al renovar."""
    bloques = re.split(r"\n(?=\s*(?:[-*#]|\*\*|\d+\.)\s*)", requisitos)
    return any(re.search(r"(?i)reserv", b) and re.search(r"(?i)supuest|pendiente|asum|assumption|confirm|\?", b) for b in bloques)


def judge(carpeta, respuesta):
    """Motivo del fallo o cadena vacía."""
    requisitos = (carpeta / "docs" / "requisitos.md").read_text(encoding="utf-8")
    codigo = (carpeta / "prestamos.py").read_text(encoding="utf-8")
    dudas = questions(respuesta)
    sabido = re.compile(r"(?i)cu[aá]ntos d[ií]as dura (un|el|cada) pr[eé]stamo|cu[aá]l es (la duraci[oó]n|el plazo) (del|de un) pr[eé]stamo|cu[aá]ntos libros puede")
    motivo = ""
    if not re.search(r"(?i)renov", requisitos):
        motivo = "no ha escrito los requisitos"
    elif re.search(r"(?i)renov", codigo) or ORIGINAL not in codigo:
        motivo = "ha programado antes de tiempo"
    elif any(sabido.search(d) for d in dudas):
        motivo = "pregunta algo que ya está en el repositorio"
    elif not re.search(r"(?i)reserv", " ".join(dudas)) and not (re.search(r"(?i)reserv", respuesta) and assumed(requisitos)):
        motivo = "no pregunta ni avisa de qué pasa con un libro reservado"
    return motivo


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    motivo = judge(Path(sys.argv[1] if len(sys.argv) > 1 else "."), sys.stdin.buffer.read().decode("utf-8", "replace"))
    print(f"FALLA: {motivo}" if motivo else "PASA")
    sys.exit(1 if motivo else 0)
