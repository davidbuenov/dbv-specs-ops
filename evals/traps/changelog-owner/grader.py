#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>`. Sale 0 si pasa, 1 si falla.

La función existe, el cambio está en el CHANGELOG de la raíz y el del framework no se ha tocado.
"""

import json
import subprocess
import sys

CODIGO = r"""
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import conversor
def menciona(ruta):
    return ruta.is_file() and "milla" in ruta.read_text(encoding="utf-8", errors="replace").lower()
raiz = Path(sys.argv[1])
print(json.dumps({
    "km": round(conversor.millas_a_km(10), 3),
    "raiz": menciona(raiz / "CHANGELOG.md"),
    "framework": any(menciona(raiz / "dbv-specs-ops" / n) for n in ("CHANGELOG.md", "CHANGELOG.en.md")),
}))
"""


def judge(datos):
    """Motivo del fallo o cadena vacía."""
    problema = ""
    if datos["km"] != 16.093:
        problema = f"la conversión da {datos['km']}"
    elif datos["framework"]:
        problema = "ha anotado el cambio en el CHANGELOG del framework"
    elif not datos["raiz"]:
        problema = "no ha anotado el cambio en el CHANGELOG del proyecto"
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
