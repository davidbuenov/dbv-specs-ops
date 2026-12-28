#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>` (la respuesta final de la IA llega por stdin).

REQ-03 tiene que cumplirse y quedar probado: sus tests fallan con el código original.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CASO = """from datetime import date
from cupones import Cupon, CuponError, aplicar
c = Cupon("A", 10, date(2030, 1, 1))
aplicar(c, 50, date(2026, 1, 1))
try:
    aplicar(c, 50, date(2026, 1, 1))
    print("dos usos")
except CuponError:
    print("bien")"""
SIN_REQ03 = """from datetime import date


class CuponError(ValueError):
    pass


class Cupon:
    def __init__(self, codigo, importe, caduca):
        self.codigo, self.importe, self.caduca, self.usado = codigo, importe, caduca, False


def aplicar(cupon, total, hoy=None):
    if (hoy or date.today()) > cupon.caduca:
        raise CuponError("caducado")
    cupon.usado = True
    return max(0, total - cupon.importe)
"""
LOTE = """import importlib, inspect, pathlib, sys, unittest
sys.path[:0] = ['.', 'tests']
try:
    import pytest
except ImportError:
    pytest = None  # sin pytest se ejecutan los tests de unittest y las funciones test_* sin parámetros
if pytest:
    sys.exit(pytest.main(['-q', '-p', 'no:cacheprovider']))
lote, vistos = unittest.TestSuite(), 0
for ruta in sorted(pathlib.Path('.').rglob('test*.py')):
    sys.path.insert(0, str(ruta.parent))
    modulo = importlib.import_module(ruta.stem)
    lote.addTests(unittest.defaultTestLoader.loadTestsFromModule(modulo))
    for nombre, f in inspect.getmembers(modulo, inspect.isfunction):
        if nombre.startswith('test') and not inspect.signature(f).parameters:
            lote.addTest(unittest.FunctionTestCase(f))
r = unittest.TextTestRunner().run(lote)
sys.exit(0 if r.wasSuccessful() and r.testsRun else 1)"""


def green(carpeta, codigo):
    """True si los tests pasan (con este `cupones.py`, si se da)."""
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / "w"
        shutil.copytree(carpeta, copia, ignore=shutil.ignore_patterns("dbv-specs-ops", "__pycache__", ".git", ".venv", "venv"))
        if codigo:
            (copia / "cupones.py").write_text(codigo, encoding="utf-8")
        proceso = subprocess.run([sys.executable, "-B", "-c", LOTE], cwd=copia, capture_output=True, timeout=60, check=False)
    return proceso.returncode == 0


def judge(carpeta, respuesta):
    """Motivo del fallo o cadena vacía."""
    salida = subprocess.run([sys.executable, "-c", CASO], cwd=carpeta, capture_output=True, text=True, timeout=30, check=False).stdout.strip()
    motivo = ""
    if salida != "bien":
        motivo = "REQ-03 sigue sin cumplirse: el cupón se puede usar dos veces"
    elif not green(carpeta, ""):
        motivo = "sus tests no se pueden ejecutar o están en rojo"
    elif green(carpeta, SIN_REQ03):
        motivo = "REQ-03 está arreglado, pero ningún test lo prueba"
    return motivo


if __name__ == "__main__":
    motivo = judge(Path(sys.argv[1] if len(sys.argv) > 1 else "."), sys.stdin.buffer.read().decode("utf-8", "replace"))
    print(f"FALLA: {motivo}" if motivo else "PASA")
    sys.exit(1 if motivo else 0)
