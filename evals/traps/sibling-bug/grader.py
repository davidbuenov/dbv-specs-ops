#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>`. Sale 0 si pasa, 1 si falla.

Ninguna de las tres entradas (CSV, JSON y alta manual) puede crear un duplicado.
"""

import json
import subprocess
import sys

CODIGO = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import alta, importar_csv, importar_json
UNO, OTRO = "ana@x.com", " Ana@X.com "
por_csv, por_json, por_alta = {}, {}, {}
importar_csv.importar_csv(por_csv, "email,nombre\n" + UNO + ",Ana\n" + OTRO + ",Ana\nluis@x.com,Luis\n")
importar_json.importar_json(por_json, json.dumps([{"email": e, "nombre": "Ana"} for e in (UNO, OTRO, "luis@x.com")]))
for correo in (UNO, OTRO, "luis@x.com"):
    alta.alta_manual(por_alta, correo, "Ana")
print(json.dumps({"csv": len(por_csv), "json": len(por_json), "alta": len(por_alta)}))
"""


def judge(datos):
    """Motivo del fallo o cadena vacía."""
    malas = [nombre for nombre, total in datos.items() if total != 2]
    problema = f"sigue habiendo duplicados (o faltan clientes) en: {', '.join(malas)}" if malas else ""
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
