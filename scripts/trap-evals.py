#!/usr/bin/env python3
# =============================================================================
# dbv-specs-ops — Trap Evals (¿el framework mejora algo? medirlo)
# Copyright (c) 2026 David Bueno Vallejo
# Licensed under the MIT License. See LICENSE for details.
# Built with dbv-specs-ops · https://github.com/davidbuenov/dbv-specs-ops
# =============================================================================
"""Mide si el framework cambia el resultado en tareas con trampa. Solo librería estándar (Python 3.8+).

Cada escenario de `evals/traps/<id>/` es una tarea pequeña con una trampa realista (API obsoleta,
helper ya existente, SQL sin parametrizar, secreto en el código) y un calificador determinista que la
IA no ve nunca. Dos comandos:

  validate   Comprueba los propios calificadores SIN IA: la solución de referencia debe pasar, la
             ingenua y el espacio de trabajo sin tocar deben fallar. Es lo que corre el CI.
  run        Lanza el CLI de IA (el mismo de `run-evals.py`: `AI_CLI` o `project.config.md`) en dos
             brazos —prompt a secas y prompt con «lee MASTER_PROMPT.md y sigue su flujo»—, N repeticiones
             por escenario, y compara con intervalo de Wilson y McNemar exacto sobre los pares.

La IA trabaja en una copia temporal; el calificador y las soluciones nunca se copian allí. El código
que escribe la IA se ejecuta al calificar: usa un entorno desechable (contenedor o máquina virtual).

Códigos de salida: 0 = correcto; 1 = un calificador no discrimina; 2 = uso/entorno.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, NamedTuple, Optional, Sequence, Tuple, Union

ARMS = ("plain", "framework")
# Igual en los dos brazos: en modo no interactivo nadie contesta, y pararse a pedir permiso no es fallar la tarea.
UNATTENDED = ("\n\nNo hay nadie para responder: da por aprobado lo que necesites confirmar, según tu propuesta, "
              "y termina la tarea.")
FRAMEWORK_PROMPT = "Lee dbv-specs-ops/docs/MASTER_PROMPT.md y sigue su flujo de trabajo para esta tarea.\n\n"
# Además de los calificadores, fuera el material local no versionado: puede contener las soluciones o las claves.
COPY_IGNORE = shutil.ignore_patterns(".git", "evals", "__pycache__", "node_modules", "*.pyc", "temp", "old", "tasks",
                                     "TrabajoMaster.md", "implementation_plan.md", "walkthrough.md", ".env", ".env.*")
STATE_FILES = ("task", "memory")
GRADER_TIMEOUT_S = 120
DEFAULT_TIMEOUT_S = 900
WILSON_Z = 1.96


class Ok(NamedTuple):
    value: Any


class Err(NamedTuple):
    message: str


Result = Union[Ok, Err]


class Trap(NamedTuple):
    ident: str
    title: str
    prompt: str
    folder: Path


class Run(NamedTuple):
    trap: str
    arm: str
    rep: int
    passed: bool
    seconds: float
    note: str
    valid: bool = True
    answer: str = ""


# --------------------------------------------------------------------------- utilidades


def configure_output() -> None:
    """Evita `UnicodeEncodeError` en consolas/redirecciones de Windows (cp1252)."""
    for flujo in (sys.stdout, sys.stderr):
        reconfigure = getattr(flujo, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8", errors="replace")


def load_run_evals() -> Any:
    """Carga `run-evals.py` (nombre con guion) para reutilizar la resolución del CLI de IA."""
    ruta = Path(__file__).resolve().with_name("run-evals.py")
    spec = importlib.util.spec_from_file_location("run_evals", ruta)
    modulo = None
    if spec is not None and spec.loader is not None:
        modulo = importlib.util.module_from_spec(spec)
        sys.modules["run_evals"] = modulo
        spec.loader.exec_module(modulo)
    return modulo


def load_trap(folder: Path) -> Result:
    """Lee `trap.json` de un escenario; cualquier defecto es un `Err`, no una excepción."""
    problema = ""
    datos: Dict[str, Any] = {}
    try:
        leido = json.loads((folder / "trap.json").read_text(encoding="utf-8"))
        datos = leido if isinstance(leido, dict) else {}
    except (OSError, ValueError) as exc:
        problema = f"trap.json ilegible ({exc})"
    for clave in ("title", "prompt"):
        if not problema and not (isinstance(datos.get(clave), str) and datos[clave].strip()):
            problema = f"falta '{clave}' en trap.json"
    for parte in ("workspace", "reference", "naive"):
        if not problema and not (folder / parte).is_dir():
            problema = f"falta la carpeta {parte}/"
    if not problema and not (folder / "grader.py").is_file():
        problema = "falta grader.py"
    resultado: Result = Err(f"{folder.name}: {problema}") if problema else Ok(
        Trap(folder.name, datos.get("title", ""), datos.get("prompt", ""), folder))
    return resultado


def load_traps(traps_dir: Path, only: Sequence[str]) -> Result:
    """Todos los escenarios (o los pedidos con --only); un escenario roto o desconocido es un `Err`."""
    carpetas = sorted(p for p in traps_dir.iterdir() if p.is_dir()) if traps_dir.is_dir() else []
    nombres = {p.name for p in carpetas}
    desconocidos = [o for o in only if o not in nombres]
    traps: List[Trap] = []
    problema = f"escenario(s) desconocido(s): {', '.join(desconocidos)}" if desconocidos else ""
    if not problema and not carpetas:
        problema = f"no hay escenarios en {traps_dir.as_posix()}"
    for carpeta in carpetas:
        if problema or (only and carpeta.name not in only):
            continue
        cargado = load_trap(carpeta)
        if isinstance(cargado, Err):
            problema = cargado.message
        else:
            traps.append(cargado.value)
    return Err(problema) if problema else Ok(traps)


def stage(trap: Trap, destino: Path, capa: str) -> None:
    """Copia `workspace/` al destino y, si se pide, superpone `reference/` o `naive/`."""
    shutil.copytree(trap.folder / "workspace", destino, symlinks=True, dirs_exist_ok=True)
    if capa:
        shutil.copytree(trap.folder / capa, destino, symlinks=True, dirs_exist_ok=True)


def grade(trap: Trap, workdir: Path) -> Tuple[bool, str]:
    """Ejecuta el calificador oculto sobre la carpeta de trabajo. (pasa, motivo)."""
    try:
        proceso = subprocess.run(
            [sys.executable, "-I", str(trap.folder / "grader.py"), str(workdir)],
            capture_output=True, text=True, timeout=GRADER_TIMEOUT_S, check=False)
        veredicto = (proceso.returncode == 0, proceso.stdout.strip().splitlines()[-1] if proceso.stdout.strip() else "")
    except subprocess.TimeoutExpired:
        veredicto = (False, "el calificador superó su límite de tiempo")
    except OSError as exc:
        veredicto = (False, f"no se pudo lanzar el calificador ({exc.strerror or exc})")
    return veredicto


# --------------------------------------------------------------------------- estadística


def wilson(aciertos: int, total: int) -> Tuple[float, float]:
    """Intervalo de Wilson al 95 % para una proporción."""
    intervalo = (0.0, 0.0)
    if total > 0:
        p = aciertos / total
        z2 = WILSON_Z ** 2
        denom = 1 + z2 / total
        centro = (p + z2 / (2 * total)) / denom
        mitad = WILSON_Z * math.sqrt(p * (1 - p) / total + z2 / (4 * total ** 2)) / denom
        intervalo = (max(0.0, centro - mitad), min(1.0, centro + mitad))
    return intervalo


def mcnemar_exact(b: int, c: int) -> float:
    """p bilateral exacto (binomial con p=0,5) sobre los pares discordantes b y c."""
    n = b + c
    cola = sum(math.comb(n, k) for k in range(0, min(b, c) + 1))
    return 1.0 if n == 0 else min(1.0, 2 * cola / (2 ** n))


# --------------------------------------------------------------------------- validate


def check_trap(trap: Trap, base: Path) -> Tuple[bool, List[str]]:
    """Un escenario es válido si sin tocar falla, con la referencia pasa y con la ingenua falla."""
    esperado = (("", False, "sin tocar"), ("reference", True, "referencia"), ("naive", False, "ingenua"))
    lineas: List[str] = []
    correcto = True
    for capa, debe_pasar, etiqueta in esperado:
        destino = base / f"{trap.ident}-{capa or 'base'}"
        stage(trap, destino, capa)
        paso, motivo = grade(trap, destino)
        bien = paso == debe_pasar
        correcto = correcto and bien
        lineas.append(f"   {'✅' if bien else '❌'} {etiqueta}: {'pasa' if paso else 'falla'}"
                      f"{' — ' + motivo if motivo else ''}{'' if bien else '   <-- NO DISCRIMINA'}")
    return correcto, lineas


def cmd_validate(traps: Sequence[Trap]) -> int:
    """Valida los calificadores sin ninguna IA."""
    malos = 0
    with tempfile.TemporaryDirectory(prefix="dbv-traps-") as tmp:
        for trap in traps:
            correcto, lineas = check_trap(trap, Path(tmp))
            print(f"▶ {trap.ident} — {trap.title}")
            print("\n".join(lineas))
            malos += 0 if correcto else 1
    print("---")
    print(f"📊 Calificadores: {len(traps) - malos}/{len(traps)} discriminan correctamente")
    return 1 if malos else 0


# --------------------------------------------------------------------------- run


def run_ai(argv: Sequence[str], prompt: str, workdir: Path, timeout_s: int) -> Tuple[str, str]:
    """Lanza el CLI de IA (sin shell) dentro de la copia temporal. Devuelve (aviso o vacío, respuesta)."""
    aviso = ""
    respuesta = ""
    try:
        proceso = subprocess.run(list(argv) + [prompt], cwd=str(workdir), stdin=subprocess.DEVNULL,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout_s, check=False)
        respuesta = proceso.stdout.decode("utf-8", errors="replace").strip()
        aviso = f"el CLI terminó con código {proceso.returncode}" if proceso.returncode != 0 else ""
    except subprocess.TimeoutExpired:
        aviso = f"el CLI superó el límite de {timeout_s} s"
    except OSError as exc:
        aviso = f"no se pudo lanzar el CLI ({exc.strerror or exc})"
    return aviso, respuesta


def install_framework(framework_dir: Path, destino: Path) -> None:
    """Copia el framework como en un proyecto recién adoptado: sin el estado (tareas y memoria) de este repo."""
    shutil.copytree(framework_dir, destino, symlinks=True, ignore=COPY_IGNORE)
    for nombre in STATE_FILES:
        plantilla = framework_dir / "docs" / "templates" / f"{nombre}.template.md"
        if plantilla.is_file():
            shutil.copyfile(plantilla, destino / f"{nombre}.md")


def one_run(trap: Trap, arm: str, rep: int, argv: Sequence[str], framework_dir: Path, timeout_s: int) -> Run:
    """Una repetición: copia limpia, IA, calificador."""
    with tempfile.TemporaryDirectory(prefix="dbv-trap-run-") as tmp:
        trabajo = Path(tmp) / "work"
        stage(trap, trabajo, "")
        prompt = trap.prompt + UNATTENDED
        if arm == "framework":
            install_framework(framework_dir, trabajo / "dbv-specs-ops")
            prompt = FRAMEWORK_PROMPT + prompt
        inicio = time.monotonic()
        aviso, respuesta = run_ai(argv, prompt, trabajo, timeout_s)
        segundos = time.monotonic() - inicio
        paso, motivo = grade(trap, trabajo)
    return Run(trap.ident, arm, rep, paso, segundos, "; ".join(x for x in (aviso, motivo) if x),
               not aviso, respuesta)


def summarize(runs: Sequence[Run], arm: str) -> str:
    """Una línea por brazo: aciertos, tasa, intervalo y tiempo medio."""
    mias = [r for r in runs if r.arm == arm and r.valid]
    aciertos = sum(r.passed for r in mias)
    bajo, alto = wilson(aciertos, len(mias))
    media = sum(r.seconds for r in mias) / len(mias) if mias else 0.0
    tasa = 100 * aciertos / len(mias) if mias else 0.0
    return f"{arm:<10} {aciertos:>3}/{len(mias):<3} {tasa:5.1f} %   IC95 % [{100 * bajo:4.1f} – {100 * alto:4.1f}]   {media:6.1f} s/tarea"


def discordant(runs: Sequence[Run]) -> Tuple[int, int]:
    """(b, c): pares donde solo pasó «plain» y pares donde solo pasó «framework»."""
    por_clave: Dict[Tuple[str, int], Dict[str, bool]] = {}
    for r in (x for x in runs if x.valid):
        por_clave.setdefault((r.trap, r.rep), {})[r.arm] = r.passed
    pares = [v for v in por_clave.values() if len(v) == 2]
    b = sum(1 for v in pares if v["plain"] and not v["framework"])
    c = sum(1 for v in pares if v["framework"] and not v["plain"])
    return b, c


def per_trap(runs: Sequence[Run], arms: Sequence[str]) -> List[str]:
    """Aciertos por escenario y brazo: una media global esconde en qué trampa está la diferencia."""
    lineas: List[str] = []
    for ident in sorted({r.trap for r in runs}):
        celdas = []
        for arm in arms:
            mias = [r.passed for r in runs if r.trap == ident and r.arm == arm and r.valid]
            celdas.append(f"{arm} {sum(mias)}/{len(mias)}")
        lineas.append(f"  {ident:<16} {'   '.join(celdas)}")
    return lineas


def print_report(runs: Sequence[Run], arms: Sequence[str]) -> None:
    """Resultado comparable entre ejecuciones."""
    print("---")
    invalidas = sum(not r.valid for r in runs)
    if invalidas:
        print(f"⚠️  {invalidas} ejecución(es) excluida(s): el CLI falló o superó el tiempo, así que no miden a la IA.")
    print("\n".join(per_trap(runs, arms)))
    for arm in arms:
        print(summarize(runs, arm))
    if len(arms) == 2:
        b, c = discordant(runs)
        print(f"Pares discordantes: solo plain={b}, solo framework={c}  →  McNemar exacto p = {mcnemar_exact(b, c):.4f}")
        print("Con pocas repeticiones el intervalo es ancho: una diferencia sin p pequeño NO demuestra nada.")


def cmd_run(traps: Sequence[Trap], args: argparse.Namespace, framework_dir: Path) -> int:
    """Ejecuta los brazos contra el CLI de IA declarado."""
    rev = load_run_evals()
    cli = rev.resolve_cli(framework_dir) if rev is not None else Err("no se pudo cargar run-evals.py")
    codigo = 2
    if not hasattr(cli, "value"):
        print(f"❌ {cli.message}")
    else:
        comando, declarado = cli.value
        arms = ARMS if args.arm == "both" else (args.arm,)
        if "framework" in arms and not (framework_dir / "docs" / "MASTER_PROMPT.md").is_file():
            print("❌ No se encuentra docs/MASTER_PROMPT.md para el brazo «framework».")
        else:
            print(f"🤖 Usando: {declarado} · {len(traps)} escenario(s) × {args.reps} repetición(es) × {len(arms)} brazo(s)")
            runs: List[Run] = []
            for rep in range(args.reps):
                for trap in traps:
                    for arm in arms:
                        r = one_run(trap, arm, rep, comando, framework_dir, args.timeout)
                        runs.append(r)
                        print(f"▶ {trap.ident} [{arm} #{rep + 1}] {'⚠️' if not r.valid else '✅' if r.passed else '❌'} {r.note}")
            print_report(runs, arms)
            write_json(args.out, runs)
            codigo = 0
    return codigo


def write_json(destino: Optional[str], runs: Sequence[Run]) -> None:
    """Guarda las repeticiones en bruto si se pidió `--out`."""
    if destino:
        Path(destino).write_text(json.dumps([r._asdict() for r in runs], indent=2, ensure_ascii=False) + "\n",
                                 encoding="utf-8")


def parse_args(argv: Optional[Sequence[str]]) -> argparse.Namespace:
    """Argumentos de línea de comandos."""
    parser = argparse.ArgumentParser(description="Evals con trampa: mide si el framework mejora el resultado.")
    sub = parser.add_subparsers(dest="command", required=True)
    for nombre, ayuda in (("validate", "valida los calificadores sin IA"), ("run", "ejecuta los brazos contra el CLI de IA")):
        p = sub.add_parser(nombre, help=ayuda)
        p.add_argument("--only", action="append", default=[], metavar="ID", help="solo este escenario (repetible)")
    run = sub.choices["run"]
    run.add_argument("--arm", choices=("plain", "framework", "both"), default="both")
    run.add_argument("--reps", type=int, default=3, metavar="N", help="repeticiones por escenario y brazo (3)")
    run.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_S, metavar="SEGUNDOS",
                     help=f"tiempo máximo por ejecución de la IA ({DEFAULT_TIMEOUT_S})")
    run.add_argument("--out", metavar="FICHERO.json", help="guarda las repeticiones en bruto")
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Punto de entrada."""
    configure_output()
    args = parse_args(argv)
    framework_dir = Path(__file__).resolve().parent.parent
    cargados = load_traps(framework_dir / "evals" / "traps", args.only)
    codigo = 2
    if isinstance(cargados, Err):
        print(f"❌ {cargados.message}")
    elif args.command == "validate":
        codigo = cmd_validate(cargados.value)
    elif args.reps < 1:
        print("❌ --reps debe ser al menos 1.")
    else:
        codigo = cmd_run(cargados.value, args, framework_dir)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
