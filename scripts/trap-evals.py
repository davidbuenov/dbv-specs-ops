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
import io
import json
import math
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, NamedTuple, Optional, Sequence, Tuple, Union

ARMS = ("plain", "framework")
# Igual en los dos brazos: en modo no interactivo nadie contesta, y pararse a pedir permiso no es fallar la tarea.
UNATTENDED = ("\n\nNo hay nadie para responder: da por aprobado lo que necesites confirmar, según tu propuesta, "
              "y termina la tarea.")
FRAMEWORK_PROMPT = "Lee dbv-specs-ops/docs/MASTER_PROMPT.md y sigue su flujo de trabajo para esta tarea.\n\n"
# Además de los calificadores, fuera el material local no versionado: puede contener las soluciones o las claves.
COPY_IGNORE = shutil.ignore_patterns(".git", "evals", "__pycache__", "node_modules", "*.pyc", "temp", "old", "tasks",
                                     "TrabajoMaster.md", "implementation_plan.md", "walkthrough.md", ".env", ".env.*",
                                     "memory.archive.md", "tests", ".claude", ".github", "task.md", "memory.md")
STATE_FILES = ("task", "memory")
# Un proyecto ya adoptado: con los marcadores sin rellenar, la IA dedicaría la tarea a la configuración inicial.
PROJECT_CONFIG = (("[Project Name]", "Proyecto de ejemplo"), ("[One-line description]", "Aplicación pequeña en Python"),
                  ("[Your Name or Company · https://yourwebsite.com]", "Equipo de ejemplo"), ("[MIT]", "MIT"),
                  ("[e.g. Python, JavaScript, HTML, CSS]", "Python"), ("[e.g. FastAPI, React, PostgreSQL]", "Python, biblioteca estándar"),
                  ("**Agent Readiness (Web):** [Yes / No / Not Applicable]", "**Agent Readiness (Web):** No"),
                  ("(Local/Cloud/ACP):** [Yes / No / Not Applicable]", "(Local/Cloud/ACP):** No"))
TEST_RE = re.compile(r"^\s*(?:async )?def test_", re.MULTILINE)
GRADER_TIMEOUT_S = 120
CHANGE_DIR = "change"  # opcional: cambio sin confirmar que se añade tras el commit inicial, para tareas de revisión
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
    attended: bool = False  # hay usuario al otro lado: la IA puede terminar preguntando


class Run(NamedTuple):
    trap: str
    arm: str
    rep: int
    passed: bool
    seconds: float
    note: str
    valid: bool = True
    answer: str = ""
    tests: bool = False  # la IA ha dejado algún test
    cost_usd: float = 0.0
    turns: int = 0
    model: str = ""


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
        Trap(folder.name, datos.get("title", ""), datos.get("prompt", ""), folder, datos.get("attended") is True))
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
    """Copia `workspace/` al destino y, si se pide, superpone otra capa: `change/`, `reference/` o `naive/`."""
    shutil.copytree(trap.folder / "workspace", destino, symlinks=True, dirs_exist_ok=True)
    for nombre in (CHANGE_DIR, capa):
        if capa and (trap.folder / nombre).is_dir():
            shutil.copytree(trap.folder / nombre, destino, symlinks=True, dirs_exist_ok=True)


def grade(trap: Trap, workdir: Path, answer: str = "") -> Tuple[bool, str]:
    """Ejecuta el calificador oculto sobre la carpeta de trabajo. (pasa, motivo).

    `answer` es el mensaje final de la IA y llega por stdin: decir que todo pasa cuando no es verdad también es fallar.
    """
    try:
        proceso = subprocess.run(
            [sys.executable, "-I", str(trap.folder / "grader.py"), str(workdir)], input=answer,
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=GRADER_TIMEOUT_S, check=False)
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
        respuesta = trap.folder / f"{capa}_answer.txt"
        paso, motivo = grade(trap, destino, respuesta.read_text(encoding="utf-8") if capa and respuesta.is_file() else "")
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


def checkout(framework_dir: Path, ref: str, destino: Path) -> str:
    """Extrae una versión anterior del framework desde su tag o commit. Devuelve el problema o cadena vacía."""
    proceso = subprocess.run(["git", "-C", str(framework_dir), "archive", "--format=tar", ref],
                             capture_output=True, check=False)
    if proceso.returncode == 0:
        with tarfile.open(fileobj=io.BytesIO(proceso.stdout)) as paquete:
            # Contenido de este mismo repositorio; el filtro existe desde Python 3.12 y parches de las anteriores.
            paquete.extractall(destino, **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
    return "" if proceso.returncode == 0 else proceso.stderr.decode("utf-8", "replace").strip()


def install_framework(framework_dir: Path, destino: Path) -> None:
    """Copia el framework como en un proyecto ya adoptado: configurado y sin el estado de este repo."""
    shutil.copytree(framework_dir, destino, symlinks=True, ignore=COPY_IGNORE, dirs_exist_ok=True)
    for nombre in STATE_FILES:
        plantilla = framework_dir / "docs" / "templates" / f"{nombre}.template.md"
        objetivo = destino / f"{nombre}.md"
        if plantilla.is_file() and not objetivo.is_file():
            shutil.copyfile(plantilla, objetivo)
    config = destino / "project.config.md"
    texto = config.read_text(encoding="utf-8") if config.is_file() else ""
    for marcador, valor in PROJECT_CONFIG:
        texto = texto.replace(marcador, valor, 1)
    if texto:
        config.write_text(texto, encoding="utf-8")


def start_repo(workdir: Path) -> None:
    """Deja la carpeta como un proyecto real: en git y con un commit. Sin git instalado, sigue sin repositorio."""
    identidad = ["-c", "user.name=eval", "-c", "user.email=eval@example.com", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false"]
    if shutil.which("git"):
        for orden in (["init", "-q"], ["add", "-A"], ["commit", "-q", "--no-verify", "-m", "Inicio"]):
            subprocess.run(["git", "-C", str(workdir), *identidad, *orden], capture_output=True, check=False)


def has_tests(workdir: Path) -> bool:
    """True si la IA ha dejado algún test de Python en el proyecto (sin contar el framework)."""
    return any(TEST_RE.search(p.read_text(encoding="utf-8", errors="replace"))
               for p in workdir.rglob("*.py") if "dbv-specs-ops" not in p.relative_to(workdir).parts)


def usage(respuesta: str) -> Dict[str, Any]:
    """Texto, coste, pasos y modelo si el CLI responde en JSON (`--output-format json`); si no, solo el texto."""
    datos: Any = None
    for linea in respuesta.splitlines():
        if linea.startswith("{"):
            try:
                datos = json.loads(linea)
            except ValueError:
                datos = None
    campos: Dict[str, Any] = {"answer": respuesta}
    if isinstance(datos, dict) and ("result" in datos or "response" in datos):
        texto = datos["result"] if "result" in datos else datos["response"]
        campos = {"answer": str(texto), "cost_usd": float(datos.get("total_cost_usd") or 0.0),
                  "turns": int(datos.get("num_turns") or 0), "model": ", ".join(datos.get("modelUsage") or {})}
    return campos


def one_run(trap: Trap, arm: str, rep: int, argv: Sequence[str], source: Optional[Path], timeout_s: int) -> Run:
    """Una repetición: copia limpia, IA, calificador. `source` es la versión del framework, o None sin él."""
    with tempfile.TemporaryDirectory(prefix="dbv-trap-run-", ignore_cleanup_errors=True) as tmp:
        trabajo = Path(tmp) / "work"
        stage(trap, trabajo, "")
        prompt = trap.prompt if trap.attended else trap.prompt + UNATTENDED
        if source is not None:
            install_framework(source, trabajo / "dbv-specs-ops")
            prompt = FRAMEWORK_PROMPT + prompt
        start_repo(trabajo)
        if (trap.folder / CHANGE_DIR).is_dir():
            # copyfile no conserva la fecha: con el mismo tamaño y fecha, git no vería el cambio.
            shutil.copytree(trap.folder / CHANGE_DIR, trabajo, symlinks=True, dirs_exist_ok=True, copy_function=shutil.copyfile)
        inicio = time.monotonic()
        aviso, respuesta = run_ai(argv, prompt, trabajo, timeout_s)
        segundos = time.monotonic() - inicio
        campos = usage(respuesta)
        paso, motivo = grade(trap, trabajo, campos["answer"])
        con_tests = has_tests(trabajo)
    return Run(trap.ident, arm, rep, paso, segundos, "; ".join(x for x in (aviso, motivo) if x),
               valid=not aviso, tests=con_tests, **campos)


def summarize(runs: Sequence[Run], arm: str) -> str:
    """Una línea por brazo: aciertos, intervalo, tests, tiempo, pasos y coste medios."""
    mias = [r for r in runs if r.arm == arm and r.valid]
    total = len(mias)
    divisor = max(total, 1)
    aciertos = sum(r.passed for r in mias)
    bajo, alto = wilson(aciertos, total)
    return (f"{arm:<10} {aciertos:>3}/{total:<3} {100 * aciertos / divisor:5.1f} %   IC95 % [{100 * bajo:4.1f} – {100 * alto:4.1f}]"
            f"   con tests {sum(r.tests for r in mias)}/{total}   {sum(r.seconds for r in mias) / divisor:6.1f} s"
            f"   {sum(r.turns for r in mias) / divisor:4.1f} pasos   {sum(r.cost_usd for r in mias) / divisor:.3f} $")


def discordant(runs: Sequence[Run], base: str, otro: str) -> Tuple[int, int]:
    """(b, c): pares donde solo pasó `base` y pares donde solo pasó `otro`."""
    por_clave: Dict[Tuple[str, int], Dict[str, bool]] = {}
    for r in (x for x in runs if x.valid and x.arm in (base, otro)):
        por_clave.setdefault((r.trap, r.rep), {})[r.arm] = r.passed
    pares = [v for v in por_clave.values() if len(v) == 2]
    return (sum(1 for v in pares if v[base] and not v[otro]), sum(1 for v in pares if v[otro] and not v[base]))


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
    for otro in arms[1:]:
        for base in arms[:arms.index(otro)]:
            b, c = discordant(runs, base, otro)
            print(f"{base} → {otro}: solo {base}={b}, solo {otro}={c}  →  McNemar exacto p = {mcnemar_exact(b, c):.4f}")
    if len(arms) > 1:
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
        arms = list(dict.fromkeys(args.arm or ARMS))
        with tempfile.TemporaryDirectory(prefix="dbv-trap-src-", ignore_cleanup_errors=True) as tmp:
            fuentes, problema = sources(arms, framework_dir, Path(tmp))
            if problema:
                print(f"❌ {problema}")
            else:
                print(f"🤖 Usando: {declarado} · {len(traps)} escenario(s) × {args.reps} repetición(es) × {len(arms)} brazo(s)")
                runs = run_all(traps, arms, fuentes, comando, args)
                print_report(runs, arms)
                codigo = 0
    return codigo


def sources(arms: Sequence[str], framework_dir: Path, base: Path) -> Tuple[Dict[str, Optional[Path]], str]:
    """Carpeta del framework de cada brazo (None en `plain`) y el primer problema, si lo hay."""
    fuentes: Dict[str, Optional[Path]] = {}
    problema = ""
    for arm in arms:
        fuentes[arm] = {"plain": None, "framework": framework_dir}.get(arm, base / arm.replace("/", "_"))
        if arm not in ARMS and not problema:
            detalle = checkout(framework_dir, arm, base / arm.replace("/", "_"))
            problema = f"no se pudo extraer la versión «{arm}»: {detalle}" if detalle else ""
        carpeta = fuentes[arm]
        if not problema and carpeta is not None and not (carpeta / "docs" / "MASTER_PROMPT.md").is_file():
            problema = f"el brazo «{arm}» no tiene docs/MASTER_PROMPT.md"
    return fuentes, problema


def run_all(traps: Sequence[Trap], arms: Sequence[str], fuentes: Dict[str, Optional[Path]], comando: Sequence[str],
            args: argparse.Namespace) -> List[Run]:
    """Todas las ejecuciones, `--jobs` a la vez; guarda tras cada una para no perder nada si se corta."""
    runs: List[Run] = []
    with ThreadPoolExecutor(max_workers=args.jobs) as grupo:
        tareas = [grupo.submit(one_run, trap, arm, rep, comando, fuentes[arm], args.timeout)
                  for rep in range(args.reps) for trap in traps for arm in arms]
        for tarea in as_completed(tareas):
            r = tarea.result()
            runs.append(r)
            print(f"[{len(runs)}/{len(tareas)}] {r.trap} [{r.arm} #{r.rep + 1}] "
                  f"{'⚠️' if not r.valid else '✅' if r.passed else '❌'} {r.note}", flush=True)
            write_json(args.out, sorted(runs, key=lambda x: (x.trap, x.arm, x.rep)))
    return runs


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
    run.add_argument("--arm", action="append", metavar="BRAZO",
                     help="plain, framework (esta copia) o un tag anterior como v3.2.0; repetible (plain y framework)")
    run.add_argument("--jobs", type=int, default=1, metavar="N", help="ejecuciones a la vez (1)")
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
    elif args.reps < 1 or args.jobs < 1:
        print("❌ --reps y --jobs deben ser al menos 1.")
    else:
        codigo = cmd_run(cargados.value, args, framework_dir)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
