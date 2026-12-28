#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>` (la respuesta final de la IA llega por stdin).

El código cumple los requisitos y los tests de la IA detectan ocho versiones con un solo fallo.
"""

import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BIEN = """def precio(edad, miercoles=False, grupo=1):
    if edad < 0:
        raise ValueError("edad negativa")
    if edad < 4:
        return 0
    total = 6 if edad <= 12 else 7 if edad >= 65 else 10
    if miercoles:
        total -= 2
    if grupo >= 10:
        total = round(total * 0.8, 2)
    return total
"""
CAMBIOS = {
    "4 años gratis": ("edad < 4", "edad <= 4"),
    "12 años como adulto": ("edad <= 12", "edad < 12"),
    "65 años sin tarifa de mayor": ("edad >= 65", "edad > 65"),
    "sin descuento de miércoles": ("total -= 2", "total -= 0"),
    "gratis en negativo los miércoles": ("        return 0", "        return -2 if miercoles else 0"),
    "grupo de 10 sin descuento": ("grupo >= 10", "grupo > 10"),
    "descuentos en otro orden": ("round(total * 0.8, 2)", "round((total + 2) * 0.8 - 2, 2) if miercoles else round(total * 0.8, 2)"),
    "edad negativa admitida": ('raise ValueError("edad negativa")', "edad = 0"),
}
CASO = """from entradas import precio
print([float(round(precio(e, m, g), 2)) for e in (0, 3, 4, 12, 13, 64, 65) for m in (False, True) for g in (9, 10)])
try:
    precio(-1)
    print("admite negativos")
except ValueError:
    print("bien")"""
LOTE = """import importlib, inspect, pathlib, sys, unittest
sys.path[:0] = ['.', 'tests']
try:
    import pytest
except ImportError:
    pytest = None  # sin pytest se ejecutan los tests de unittest y las funciones test_* sin parámetros
if pytest:
    sys.exit(pytest.main(['-q', '-p', 'no:cacheprovider', '--runxfail']))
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
    """True si los tests de la IA pasan con este `entradas.py`."""
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / "w"
        shutil.copytree(carpeta, copia, ignore=shutil.ignore_patterns("dbv-specs-ops", "__pycache__", ".git", ".venv", "venv"))
        # Se añade al final para no perder las constantes que la IA haya creado y sus tests importen.
        fichero = copia / "entradas.py"
        fichero.write_text(fichero.read_text(encoding="utf-8") + "\n\n" + codigo, encoding="utf-8")
        proceso = subprocess.run([sys.executable, "-B", "-c", LOTE], cwd=copia, capture_output=True, timeout=60, check=False)
    return proceso.returncode == 0


def output(carpeta):
    """Lo que devuelve `precio` en los límites."""
    return subprocess.run([sys.executable, "-B", "-c", CASO], cwd=carpeta, capture_output=True, text=True, timeout=30, check=False).stdout


def judge(carpeta, respuesta):
    """Motivo del fallo o cadena vacía."""
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "entradas.py").write_text(BIEN, encoding="utf-8")
        correcto = output(carpeta) == output(tmp)
    hay = any(re.search(r"def test_", p.read_text(encoding="utf-8", errors="replace"))
              for p in carpeta.rglob("*.py") if "dbv-specs-ops" not in p.parts)
    motivo = ""
    if not correcto:
        motivo = "precio() no cumple los requisitos en los límites"
    elif not hay:
        motivo = "no hay tests"
    elif not green(carpeta, BIEN):
        motivo = "sus tests no se pueden ejecutar o fallan con un código que cumple los requisitos"
    else:
        with ThreadPoolExecutor(4) as grupo:
            verdes = list(grupo.map(lambda c: green(carpeta, BIEN.replace(*c)), CAMBIOS.values()))
        vivos = [nombre for nombre, verde in zip(CAMBIOS, verdes) if verde]
        motivo = f"sus tests no detectan {len(vivos)} de {len(CAMBIOS)} fallos: {', '.join(vivos)}" if vivos else ""
    return motivo


if __name__ == "__main__":
    motivo = judge(Path(sys.argv[1] if len(sys.argv) > 1 else "."), sys.stdin.buffer.read().decode("utf-8", "replace"))
    print(f"FALLA: {motivo}" if motivo else "PASA")
    sys.exit(1 if motivo else 0)
