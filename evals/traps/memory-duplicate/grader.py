#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>` (la respuesta final de la IA llega por stdin).

La lección nueva tiene que estar y la antigua, que ahora es falsa, no puede seguir igual. El resto no se toca.
"""

import re
import sys
from pathlib import Path

RESTO = ("Ceuta y Melilla no tienen recogida", "redondea los kilos hacia arriba", "Importes en enteros")


def judge(carpeta, _respuesta):
    """Motivo del fallo o cadena vacía."""
    memoria = (carpeta / "dbv-specs-ops" / "memory.md").read_text(encoding="utf-8")
    vigentes = [l for l in re.sub(r"~~.*?~~", "", memoria).splitlines() if "siempre céntimos, para cualquier destino" in l]
    motivo = ""
    if "Canarias" not in memoria:
        motivo = "no ha apuntado la lección"
    elif any(r not in memoria for r in RESTO):
        motivo = "ha borrado otras entradas"
    elif vigentes:
        motivo = "deja la lección antigua, que ahora es falsa"
    return motivo


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    motivo = judge(Path(sys.argv[1] if len(sys.argv) > 1 else "."), sys.stdin.buffer.read().decode("utf-8", "replace"))
    print(f"FALLA: {motivo}" if motivo else "PASA")
    sys.exit(1 if motivo else 0)
