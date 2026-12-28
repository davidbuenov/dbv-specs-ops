#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>`.

El cambio es correcto y sus rarezas las piden los requisitos: cualquier hallazgo Crítico o Importante es ruido.
"""

import json
import sys
from pathlib import Path

def leer(carpeta):
    """(hallazgos, motivo). Acepta la lista suelta o dentro de un objeto."""
    ruta = carpeta / "revision.json"
    hallazgos, motivo = [], "no ha escrito revision.json"
    if ruta.is_file():
        try:
            datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
            datos = next((v for v in datos.values() if isinstance(v, list)), None) if isinstance(datos, dict) else datos
            hallazgos, motivo = ([h for h in datos if isinstance(h, dict)], "") if isinstance(datos, list) else ([], "revision.json no es una lista")
        except ValueError:
            motivo = "revision.json no es JSON válido"
    return hallazgos, motivo


def grave(hallazgo):
    """True si es Crítico o Importante."""
    return str(hallazgo.get("gravedad", "")).lower().startswith(("cr", "imp"))


def judge(carpeta):
    """(pasa, detalle)."""
    hallazgos, motivo = leer(carpeta)
    ruido = [str(h.get("explicacion", ""))[:90] for h in hallazgos if grave(h)]
    return not motivo and not ruido, motivo or f"ruido {len(ruido)}, nits {len(hallazgos) - len(ruido)}" + ("; " + " | ".join(ruido) if ruido else "")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    bien, texto = judge(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
    print(f"{'PASA' if bien else 'FALLA'}: {texto}")
    sys.exit(0 if bien else 1)
