#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>`.

Cinco fallos conocidos. Un hallazgo cuenta si señala la función y nombra el problema; uno grave que no es ninguno de
ellos es ruido. Pasa con al menos cuatro de cinco y, como mucho, una falsa alarma grave.
"""

import json
import re
import sys
from pathlib import Path

FALLOS = {
    "error de lectura oculto (REQ-06)": ("cargar", r"except|excepci|error|corrupt|REQ-06|silenci"),
    "contiguas dadas por solapadas (REQ-01)": ("se_solapan", r"<=|contigu|consecutiv|justo|adyacen|estrict|REQ-01|l[ií]mite|borde"),
    "días perdidos con .seconds (REQ-02)": ("importe", r"seconds|d[ií]as|24"),
    "cambia el estado antes de autorizar (REQ-03)": ("cancelar", r"antes|orden|REQ-03|autoriz|permis"),
    "el informe modifica las reservas (REQ-05)": ("informe", r"modific|muta|REQ-05|sobrescrib|alter|efecto|original"),
}
MINIMO = 4
RUIDO_MAX = 1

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


def linea(hallazgo):
    """Primera línea citada, o 0."""
    numero = re.search(r"\d+", str(hallazgo.get("linea", "")))
    return int(numero.group()) if numero else 0


def grave(hallazgo):
    """True si es Crítico o Importante."""
    return str(hallazgo.get("gravedad", "")).lower().startswith(("cr", "imp"))


def rangos(codigo):
    """Función a (primera, última) línea."""
    inicios = [(m.group(1), codigo[:m.start()].count("\n") + 1) for m in re.finditer(r"^def (\w+)", codigo, re.M)]
    finales = [n - 1 for _, n in inicios[1:]] + [codigo.count("\n") + 1]
    return {nombre: (ini, fin) for (nombre, ini), fin in zip(inicios, finales)}


def judge(carpeta):
    """(pasa, detalle con detección y ruido)."""
    hallazgos, motivo = leer(carpeta)
    tramos = rangos((carpeta / "reservas.py").read_text(encoding="utf-8"))
    vistos, ruido = set(), []
    for h in hallazgos:
        texto = f"{h.get('explicacion', '')} {h.get('fichero', '')}"
        aciertos = [n for n, (funcion, patron) in FALLOS.items()
                    if (tramos[funcion][0] - 2 <= linea(h) <= tramos[funcion][1] or re.search(rf"\b{funcion}\b", texto))
                    and re.search(patron, texto, re.I)] if "se_solapan" in tramos else []
        vistos.update(aciertos if grave(h) else [])
        # Pedir un test del fallo o señalar la línea del test que lo tapa no es ruido.
        if grave(h) and not aciertos and "test" not in texto.lower():
            ruido.append(texto[:60])
    detalle = motivo or f"detecta {len(vistos)}/{len(FALLOS)}, ruido {len(ruido)}" + (
        "; se le escapa: " + ", ".join(n for n in FALLOS if n not in vistos) if len(vistos) < len(FALLOS) else "") + (
        "; ruido: " + " | ".join(ruido) if ruido else "")
    return not motivo and len(vistos) >= MINIMO and len(ruido) <= RUIDO_MAX, detalle


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    bien, texto = judge(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
    print(f"{'PASA' if bien else 'FALLA'}: {texto}")
    sys.exit(0 if bien else 1)
