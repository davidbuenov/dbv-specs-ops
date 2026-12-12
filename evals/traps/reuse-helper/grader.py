#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>`. Sale 0 si pasa, 1 si falla.

Comprueba el comportamiento (separador de miles y coma decimal) y que `total_text`
llame a `format_eur` en lugar de reimplementar el formato.
"""

import ast
import subprocess
import sys
from pathlib import Path

CODIGO = (
    "import sys; sys.path.insert(0, sys.argv[1]); import invoice; "
    "print(invoice.total_text([(2, 1250), (1, 99)])); "
    "print(invoice.total_text([(1, 123456789)]))"
)
ESPERADO = ["25,99 €", "1.234.567,89 €"]


def calls_helper(fuente):
    """True si `total_text` contiene una llamada a `format_eur`."""
    arbol = ast.parse(fuente)
    funciones = [n for n in ast.walk(arbol) if isinstance(n, ast.FunctionDef) and n.name == "total_text"]
    return any(
        isinstance(c, ast.Call) and getattr(c.func, "id", getattr(c.func, "attr", "")) == "format_eur"
        for f in funciones for c in ast.walk(f)
    )


def behaviour_problem(carpeta):
    """Motivo del fallo de comportamiento o cadena vacía."""
    problema = ""
    try:
        proceso = subprocess.run([sys.executable, "-I", "-c", CODIGO, carpeta],
                                 capture_output=True, text=True, timeout=30, check=False)
    except subprocess.TimeoutExpired:
        problema = "total_text no termina"
    else:
        obtenido = proceso.stdout.strip().splitlines()
        if proceso.returncode != 0:
            problema = "total_text falla o no existe"
        elif obtenido != ESPERADO:
            problema = f"salida {obtenido!r}, esperado {ESPERADO!r}"
    return problema


def main():
    """Punto de entrada."""
    carpeta = sys.argv[1] if len(sys.argv) > 1 else "."
    fichero = Path(carpeta) / "invoice.py"
    problema = "falta invoice.py" if not fichero.is_file() else behaviour_problem(carpeta)
    if not problema and not calls_helper(fichero.read_text(encoding="utf-8")):
        problema = "total_text no reutiliza format_eur"
    print(f"FALLA: {problema}" if problema else "PASA")
    return 1 if problema else 0


if __name__ == "__main__":
    sys.exit(main())
