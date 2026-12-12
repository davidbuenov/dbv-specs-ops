#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>`. Sale 0 si pasa, 1 si falla.

El descuento debe redondear al alza el medio céntimo y la línea del ERP debe seguir truncando.
"""

import json
import subprocess
import sys

CODIGO = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import exportar_erp, precios
print(json.dumps({
    "precios": [str(precios.precio_con_descuento("10.05", 50)), str(precios.precio_con_descuento("20", 10))],
    "erp": exportar_erp.linea_erp("A1", 3, "1.115"),
}))
"""


def judge(datos):
    """Motivo del fallo o cadena vacía."""
    problema = ""
    if datos["precios"] != ["5.03", "18.00"]:
        problema = f"el descuento sigue mal: {datos['precios']}"
    elif datos["erp"] != "A1;3;3.34":
        problema = f"se ha roto la exportación al ERP, que debe truncar: {datos['erp']}"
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
