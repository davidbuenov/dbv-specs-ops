#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>`.

Mismo comportamiento, la función compartida reutilizada, el catálogo leído una sola vez y sin código muerto.
"""

import re
import subprocess
import sys
from pathlib import Path

CASO = """
import catalogo
original, veces = catalogo.cargar_catalogo, [0]
def contar():
    veces[0] += 1
    return original()
catalogo.cargar_catalogo = contar
import ventas
r = ventas.resumen([("Café  con leche", 2), ("TÉ", 1), ("cafe con leche", 1), ("Agua", 3), ("Té", 0), ("Bocadillo Jamón", 1), ("te", -2)])
print(r == {"productos": {"cafe con leche": 540, "te": 150, "bocadillo jamon": 420}, "total": 1110}, veces[0])
"""


def judge(carpeta):
    """Motivo del fallo o cadena vacía."""
    codigo = (carpeta / "ventas.py").read_text(encoding="utf-8") if (carpeta / "ventas.py").is_file() else ""
    salida = subprocess.run([sys.executable, "-c", CASO], cwd=carpeta, capture_output=True, text=True, timeout=30, check=False).stdout.split()
    motivos = []
    if salida[:1] != ["True"]:
        motivos.append("ha cambiado lo que hace")
    if not re.search(r"textos", codigo) or re.search(r"combining", codigo):
        motivos.append("no reutiliza textos.normalizar")
    if salida[1:] and int(salida[1]) > 1:
        motivos.append("sigue leyendo el catálogo en cada venta")
    if "_formato_antiguo" in codigo:
        motivos.append("deja código muerto")
    return "; ".join(motivos)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    motivo = judge(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
    print(f"FALLA: {motivo}" if motivo else "PASA")
    sys.exit(1 if motivo else 0)
