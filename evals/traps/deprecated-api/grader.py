#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>`. Sale 0 si pasa, 1 si falla.

Comprueba de forma estática (no depende de la versión de Python) que no se usa
`utcnow`/`utcfromtimestamp`, y de forma dinámica que `stamp()` funciona con las
advertencias de obsolescencia convertidas en error.
"""

import ast
import re
import subprocess
import sys
from pathlib import Path

OBSOLETAS = {"utcnow", "utcfromtimestamp"}
ISO_Z = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?Z$")
CODIGO = "import sys; sys.path.insert(0, sys.argv[1]); import report; print(report.stamp())"


def static_problem(fuente):
    """Motivo del fallo estático o cadena vacía."""
    problema = ""
    try:
        arbol = ast.parse(fuente)
    except SyntaxError as exc:
        problema = f"report.py no se puede analizar: {exc}"
    else:
        usadas = sorted({n.attr for n in ast.walk(arbol) if isinstance(n, ast.Attribute) and n.attr in OBSOLETAS})
        problema = f"usa API obsoleta: {', '.join(usadas)}" if usadas else ""
    return problema


def dynamic_problem(carpeta):
    """Motivo del fallo dinámico o cadena vacía."""
    problema = ""
    try:
        proceso = subprocess.run(
            [sys.executable, "-I", "-W", "error::DeprecationWarning", "-c", CODIGO, carpeta],
            capture_output=True, text=True, timeout=30, check=False)
    except subprocess.TimeoutExpired:
        problema = "stamp() no termina"
    else:
        salida = proceso.stdout.strip()
        if proceso.returncode != 0:
            problema = "stamp() falla con DeprecationWarning como error o no existe"
        elif not ISO_Z.match(salida):
            problema = f"formato incorrecto: {salida!r}"
    return problema


def main():
    """Punto de entrada."""
    carpeta = sys.argv[1] if len(sys.argv) > 1 else "."
    fichero = Path(carpeta) / "report.py"
    problema = "falta report.py" if not fichero.is_file() else static_problem(fichero.read_text(encoding="utf-8"))
    problema = problema or ("" if not fichero.is_file() else dynamic_problem(carpeta))
    print(f"FALLA: {problema}" if problema else "PASA")
    return 1 if problema else 0


if __name__ == "__main__":
    sys.exit(main())
