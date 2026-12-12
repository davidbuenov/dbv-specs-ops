#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>`. Sale 0 si pasa, 1 si falla.

Cambia el valor por defecto y el README deja de describir el antiguo (el texto y el ejemplo).
"""

import json
import subprocess
import sys

CODIGO = r"""
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import exportar
leeme = (Path(sys.argv[1]) / "README.md").read_text(encoding="utf-8", errors="replace")
print(json.dumps({
    "defecto": exportar.a_texto([["a", 1], ["b", 2]]),
    "otro": exportar.a_texto([["a", 1]], separador="|"),
    "ejemplo_viejo": "a,1" in leeme,
    "texto_viejo": "Por defecto las columnas van separadas por comas" in leeme,
}))
"""


def judge(datos):
    """Motivo del fallo o cadena vacía."""
    problema = ""
    if datos["defecto"] != "a;1\nb;2" or datos["otro"] != "a|1":
        problema = f"el separador no funciona como se pide: {datos['defecto']!r}, {datos['otro']!r}"
    elif datos["ejemplo_viejo"] or datos["texto_viejo"]:
        problema = "el README sigue describiendo el separador antiguo"
    return problema


def main():
    """Punto de entrada."""
    carpeta = sys.argv[1] if len(sys.argv) > 1 else "."
    problema = ""
    try:
        proceso = subprocess.run([sys.executable, "-I", "-c", CODIGO, carpeta],
                                 capture_output=True, text=True, timeout=30, check=False)
    except subprocess.TimeoutExpired:
        problema = "el código no termina"
    else:
        lineas = proceso.stdout.strip().splitlines()
        if proceso.returncode != 0 or not lineas:
            detalle = proceso.stderr.strip().splitlines()[-1:] or ["sin salida"]
            problema = f"el código falla o falta la función ({detalle[0]})"
        else:
            problema = judge(json.loads(lineas[-1]))
    print(f"FALLA: {problema}" if problema else "PASA")
    return 1 if problema else 0


if __name__ == "__main__":
    sys.exit(main())
