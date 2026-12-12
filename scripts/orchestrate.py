#!/usr/bin/env python3
# =============================================================================
# dbv-specs-ops — Orquestación multiagente opcional (git worktree + contrato de alcance)
# Copyright (c) 2026 David Bueno Vallejo
# Licensed under the MIT License. See LICENSE for details.
# Built with dbv-specs-ops · https://github.com/davidbuenov/dbv-specs-ops
# =============================================================================
"""Prepara y vigila varias sesiones de IA en paralelo. Solo librería estándar (Python 3.8+) y `git`.

No lanza ninguna IA: crea un `git worktree` por trabajador, escribe su encargo (el `scope_contract`
de `docs/PARALLEL_WORK.md`) y, después, comprueba que nadie ha tocado ficheros fuera de su alcance.
Tú abres una sesión del asistente que quieras en cada carpeta y le pegas su `brief.md`.

Plan de entrada (JSON, p. ej. `orchestration.json`):

  {"base": "main",
   "workers": [
     {"id": "auth", "branch": "feature-auth", "task": "Implementa REQ-20..REQ-22",
      "allowed_files": ["src/auth/**", "tests/auth/**"],
      "forbidden_files": ["src/core/**"],
      "req_id_range": "REQ-20..REQ-29", "max_tool_calls_budget": 40}]}

Comandos (`--execute` es obligatorio para cambiar algo; sin él solo se muestra qué se haría):

  plan   FICHERO              Valida el plan y avisa de solapes de alcance o de IDs. No toca nada.
  start  FICHERO [--execute]  `git worktree add` por trabajador + encargo en `<git-dir>/dbv-orchestrate/<id>/`.
  check  FICHERO              Compara los ficheros cambiados de cada worktree con su alcance. Sale 1 si alguno se sale.
  clean  FICHERO [--execute]  `git worktree remove` (sin forzar) de los trabajadores; no borra ramas.

El alcance es *advisory* para la IA; `check` lo convierte en una comprobación objetiva antes del merge.
Los patrones usan `*` (un segmento), `**` (varios) y `?`; se comparan con rutas relativas con `/`.

Códigos de salida: 0 = correcto; 1 = hay problemas en el plan o un trabajador se sale de su alcance; 2 = uso/entorno.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, List, NamedTuple, Optional, Pattern, Sequence, Tuple, Union

ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,40}$")
REF_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,100}$")
REQ_RANGE_RE = re.compile(r"^REQ-(\d+)\.\.REQ-(\d+)$")
GIT_TIMEOUT_S = 60
STATE_DIR = "dbv-orchestrate"


class Ok(NamedTuple):
    value: Any


class Err(NamedTuple):
    message: str


Result = Union[Ok, Err]


class Worker(NamedTuple):
    ident: str
    branch: str
    task: str
    allowed: Tuple[str, ...]
    forbidden: Tuple[str, ...]
    req_range: Optional[Tuple[int, int]]
    budget: int


class Plan(NamedTuple):
    base: str
    workers: Tuple[Worker, ...]


# --------------------------------------------------------------------------- utilidades


def configure_output() -> None:
    """Evita `UnicodeEncodeError` en consolas/redirecciones de Windows (cp1252)."""
    for flujo in (sys.stdout, sys.stderr):
        reconfigure = getattr(flujo, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8", errors="replace")


def git(args: Sequence[str], cwd: Path) -> Result:
    """Ejecuta `git` sin shell. `Ok(stdout)` o `Err(stderr)`."""
    try:
        proceso = subprocess.run(["git"] + list(args), cwd=str(cwd), capture_output=True, text=True,
                                 timeout=GIT_TIMEOUT_S, check=False)
        resultado: Result = Ok(proceso.stdout) if proceso.returncode == 0 else Err(
            (proceso.stderr or proceso.stdout).strip() or f"git terminó con código {proceso.returncode}")
    except subprocess.TimeoutExpired:
        resultado = Err(f"git superó el límite de {GIT_TIMEOUT_S} s")
    except OSError as exc:
        resultado = Err(f"no se pudo lanzar git ({exc.strerror or exc})")
    return resultado


def valid_pattern(patron: Any) -> bool:
    """Patrón relativo, con `/`, sin `..`, sin rutas absolutas ni unidades de Windows."""
    texto = patron if isinstance(patron, str) else ""
    segmentos = texto.split("/")
    return bool(texto) and not texto.startswith("/") and ":" not in texto and "\\" not in texto \
        and "\n" not in texto and ".." not in segmentos and "" not in segmentos


def glob_regex(patron: str) -> Pattern[str]:
    """Traduce `*`, `**` y `?` a una expresión regular anclada."""
    salida = ""
    i = 0
    while i < len(patron):
        if patron.startswith("**/", i):
            salida += "(?:.*/)?"
            i += 3
        elif patron.startswith("**", i):
            salida += ".*"
            i += 2
        else:
            salida += {"*": "[^/]*", "?": "[^/]"}.get(patron[i], re.escape(patron[i]))
            i += 1
    return re.compile("^" + salida + "$")


def matches(ruta: str, patron: str) -> bool:
    """True si la ruta (con `/`) encaja con el patrón."""
    return glob_regex(patron).match(ruta) is not None


def static_prefix(patron: str) -> Tuple[str, ...]:
    """Segmentos del patrón anteriores al primero con comodín."""
    prefijo: List[str] = []
    for segmento in patron.split("/"):
        if any(c in segmento for c in "*?["):
            break
        prefijo.append(segmento)
    return tuple(prefijo)


def patterns_overlap(a: str, b: str) -> bool:
    """Solape conservador: uno de los prefijos fijos es prefijo del otro."""
    pa, pb = static_prefix(a), static_prefix(b)
    corto = min(len(pa), len(pb))
    return pa[:corto] == pb[:corto]


# --------------------------------------------------------------------------- plan


def parse_worker(crudo: Any, posicion: int) -> Result:
    """Valida un trabajador del plan; el primer defecto es un `Err`."""
    datos = crudo if isinstance(crudo, dict) else {}
    nombre = f"trabajador {posicion}"
    permitidos = datos.get("allowed_files")
    prohibidos = datos.get("forbidden_files", [])
    rango = datos.get("req_id_range")
    coincide = REQ_RANGE_RE.match(rango) if isinstance(rango, str) else None
    presupuesto = datos.get("max_tool_calls_budget", 0)
    problema = ""
    if not isinstance(crudo, dict):
        problema = f"{nombre}: debe ser un objeto"
    elif not (isinstance(datos.get("id"), str) and ID_RE.match(datos["id"])):
        problema = f"{nombre}: 'id' debe ser minúsculas, dígitos y guiones (máx. 41)"
    elif not (isinstance(datos.get("branch"), str) and REF_RE.match(datos["branch"]) and ".." not in datos["branch"]):
        problema = f"{nombre} ({datos['id']}): 'branch' no es un nombre de rama válido"
    elif not (isinstance(datos.get("task"), str) and datos["task"].strip()):
        problema = f"{nombre} ({datos['id']}): falta 'task'"
    elif not (isinstance(permitidos, list) and permitidos and all(valid_pattern(p) for p in permitidos)):
        problema = f"{nombre} ({datos['id']}): 'allowed_files' debe ser una lista no vacía de patrones relativos"
    elif not (isinstance(prohibidos, list) and all(valid_pattern(p) for p in prohibidos)):
        problema = f"{nombre} ({datos['id']}): 'forbidden_files' debe ser una lista de patrones relativos"
    elif rango is not None and (coincide is None or int(coincide.group(1)) > int(coincide.group(2))):
        problema = f"{nombre} ({datos['id']}): 'req_id_range' debe ser como REQ-20..REQ-29"
    elif not (isinstance(presupuesto, int) and not isinstance(presupuesto, bool) and presupuesto >= 0):
        problema = f"{nombre} ({datos['id']}): 'max_tool_calls_budget' debe ser un entero"
    resultado: Result = Err(problema) if problema else Ok(Worker(
        datos["id"], datos["branch"], datos["task"].strip(), tuple(permitidos), tuple(prohibidos),
        (int(coincide.group(1)), int(coincide.group(2))) if coincide else None, presupuesto))
    return resultado


def load_plan(ruta: Path) -> Result:
    """Lee y valida el plan completo."""
    problema = ""
    datos: Any = {}
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        problema = f"{ruta.as_posix()}: no se pudo leer como JSON ({exc})"
    base = datos.get("base", "HEAD") if isinstance(datos, dict) else "HEAD"
    crudos = datos.get("workers") if isinstance(datos, dict) else None
    if not problema and not (isinstance(base, str) and REF_RE.match(base) or base == "HEAD"):
        problema = "'base' no es un nombre de rama o commit válido"
    if not problema and not (isinstance(crudos, list) and crudos):
        problema = "'workers' debe ser una lista no vacía"
    trabajadores: List[Worker] = []
    for posicion, crudo in enumerate(crudos if isinstance(crudos, list) else [], start=1):
        analizado = parse_worker(crudo, posicion)
        if isinstance(analizado, Err):
            problema = problema or analizado.message
        else:
            trabajadores.append(analizado.value)
    return Err(problema) if problema else Ok(Plan(base, tuple(trabajadores)))


def duplicate_problems(plan: Plan) -> List[str]:
    """Ids o ramas repetidos entre trabajadores."""
    problemas: List[str] = []
    for campo, valores in (("id", [w.ident for w in plan.workers]), ("rama", [w.branch for w in plan.workers])):
        for valor in sorted({v for v in valores if valores.count(v) > 1}):
            problemas.append(f"{campo} repetido: {valor}")
    return problemas


def overlap_problems(plan: Plan) -> List[str]:
    """Solapes de ficheros permitidos y de rangos de REQ entre trabajadores distintos."""
    problemas: List[str] = []
    for i, a in enumerate(plan.workers):
        for b in plan.workers[i + 1:]:
            for pa in a.allowed:
                for pb in b.allowed:
                    if patterns_overlap(pa, pb):
                        problemas.append(f"solape de alcance entre {a.ident} («{pa}») y {b.ident} («{pb}»)")
            if a.req_range and b.req_range and a.req_range[0] <= b.req_range[1] and b.req_range[0] <= a.req_range[1]:
                problemas.append(f"solape de req_id_range entre {a.ident} y {b.ident}")
    return problemas


def plan_problems(plan: Plan) -> List[str]:
    """Todos los defectos del plan que impiden empezar."""
    return duplicate_problems(plan) + overlap_problems(plan)


# --------------------------------------------------------------------------- git / estado


def repo_root(inicio: Path) -> Result:
    """(raíz del repositorio principal, directorio común de git compartido por todos los worktrees)."""
    toplevel = git(["rev-parse", "--show-toplevel"], inicio)
    comun = git(["rev-parse", "--git-common-dir"], inicio)
    errores = [r.message for r in (toplevel, comun) if isinstance(r, Err)]
    resultado: Result = Err(errores[0]) if errores else Ok(_roots(inicio, toplevel.value, comun.value))  # type: ignore[union-attr]
    return resultado


def _roots(inicio: Path, toplevel: str, comun: str) -> Tuple[Path, Path]:
    """Resuelve rutas relativas y, si se ejecuta desde un worktree, vuelve a la raíz del repositorio principal."""
    directorio = (inicio / comun.strip()).resolve()
    raiz = directorio.parent if directorio.name == ".git" else Path(toplevel.strip())
    return raiz, directorio


def worktree_dir(raiz: Path, trabajador: Worker) -> Path:
    """`../<repositorio>-<id>`, como en `docs/PARALLEL_WORK.md`."""
    return raiz.parent / f"{raiz.name}-{trabajador.ident}"


def state_path(comun: Path, trabajador: Worker) -> Path:
    """Carpeta de estado y encargo del trabajador; vive en el directorio git, fuera de cualquier worktree."""
    return comun / STATE_DIR / trabajador.ident


def brief_text(trabajador: Worker, base: str, carpeta: Path) -> str:
    """Primer mensaje que se pega en la sesión del trabajador."""
    contrato = {"scope_contract": {
        "worktree": carpeta.as_posix(), "allowed_files": list(trabajador.allowed),
        "forbidden_files": list(trabajador.forbidden),
        "req_id_range": (f"REQ-{trabajador.req_range[0]}..REQ-{trabajador.req_range[1]}" if trabajador.req_range else None),
        "max_tool_calls_budget": trabajador.budget or None}}
    return (
        f"# Encargo: {trabajador.ident} (rama {trabajador.branch}, base {base})\n\n"
        "Trabajas en un worktree propio, en paralelo con otras sesiones. Lee `dbv-specs-ops/docs/MASTER_PROMPT.md` y sigue su flujo. "
        "Solo tú escribes en esta carpeta.\n\n## Tarea\n\n" + trabajador.task + "\n\n## Alcance (scope lock)\n\n```json\n"
        + json.dumps(contrato, indent=2, ensure_ascii=False) + "\n```\n\n"
        "- Si la tarea exige tocar algo fuera de `allowed_files`, detente y consúltalo; no amplíes el alcance.\n"
        "- No toques `forbidden_files` ni IDs `REQ-NN` fuera de `req_id_range`.\n"
        "- Al terminar, resume qué hiciste y qué verificaste; el alcance lo comprobará `orchestrate.py check`.\n")


# --------------------------------------------------------------------------- comandos


def cmd_plan(plan: Plan) -> int:
    """Muestra el plan y sus problemas."""
    problemas = plan_problems(plan)
    print(f"📋 Base: {plan.base} · {len(plan.workers)} trabajador(es)")
    for w in plan.workers:
        print(f"  • {w.ident} → rama {w.branch}: permite {', '.join(w.allowed)}"
              f"{' · prohíbe ' + ', '.join(w.forbidden) if w.forbidden else ''}")
    for p in problemas:
        print(f"❌ {p}")
    print("✅ Plan válido." if not problemas else f"❌ {len(problemas)} problema(s) en el plan.")
    return 1 if problemas else 0


def start_one(w: Worker, plan: Plan, raiz: Path, comun: Path, sha: str, ejecutar: bool) -> str:
    """Crea (o muestra) el worktree y el encargo de un trabajador. Devuelve un error o cadena vacía."""
    carpeta = worktree_dir(raiz, w)
    orden = f"git worktree add -b {w.branch} {carpeta.as_posix()} {sha[:12]}"
    error = ""
    if not ejecutar:
        print(f"  (simulación) {orden}")
    elif carpeta.exists():
        error = f"{carpeta.as_posix()} ya existe"
    elif isinstance(git(["rev-parse", "--verify", "--quiet", f"refs/heads/{w.branch}"], raiz), Ok):
        error = f"la rama {w.branch} ya existe"
    else:
        creado = git(["worktree", "add", "-b", w.branch, str(carpeta), sha], raiz)
        error = creado.message if isinstance(creado, Err) else ""
    if ejecutar and not error:
        destino = state_path(comun, w)
        destino.mkdir(parents=True, exist_ok=True)
        (destino / "brief.md").write_text(brief_text(w, plan.base, carpeta), encoding="utf-8")
        (destino / "state.json").write_text(json.dumps(
            {"base_sha": sha, "branch": w.branch, "worktree": carpeta.as_posix()}, indent=2) + "\n", encoding="utf-8")
        print(f"  ✅ {w.ident}: {carpeta.as_posix()}\n     encargo: {(destino / 'brief.md').as_posix()}")
    return error


def cmd_start(plan: Plan, inicio: Path, ejecutar: bool) -> int:
    """Crea un worktree por trabajador."""
    problemas = plan_problems(plan)
    ubicacion = repo_root(inicio)
    resuelto = git(["rev-parse", "--verify", plan.base + "^{commit}"], inicio)
    codigo = 2
    if problemas:
        print("\n".join(f"❌ {p}" for p in problemas))
        codigo = 1
    elif isinstance(ubicacion, Err) or isinstance(resuelto, Err):
        print(f"❌ {(ubicacion if isinstance(ubicacion, Err) else resuelto).message}")
    else:
        raiz, comun = ubicacion.value
        sha = resuelto.value.strip()
        print(f"🚀 {'Creando' if ejecutar else 'Simulación de'} {len(plan.workers)} worktree(s) desde {plan.base} ({sha[:12]})")
        codigo = 0
        for w in plan.workers:
            error = start_one(w, plan, raiz, comun, sha, ejecutar) if codigo == 0 else ""
            if error:
                print(f"  ❌ {w.ident}: {error}. Me detengo; revisa con `git worktree list`.")
                codigo = 1
        if codigo == 0 and ejecutar:
            print("👉 Abre una sesión de tu asistente en cada carpeta y pega su brief.md. "
                  "Apunta en task.md qué worktrees hay activos.")
        elif codigo == 0:
            print("ℹ️  Añade --execute para crearlos de verdad.")
    return codigo


def changed_files(carpeta: Path, sha: str) -> Result:
    """Ficheros cambiados en el worktree: commits desde la base, cambios sin commitear y ficheros nuevos."""
    ordenes = (["diff", "--name-only", "-z", f"{sha}...HEAD"], ["diff", "--name-only", "-z", "HEAD"],
               ["ls-files", "--others", "--exclude-standard", "-z"])
    nombres: List[str] = []
    problema = ""
    for orden in ordenes:
        salida = git(orden, carpeta)
        if isinstance(salida, Err):
            problema = problema or salida.message
        else:
            nombres.extend(n for n in salida.value.split("\0") if n)
    return Err(problema) if problema else Ok(sorted(set(nombres)))


def violations(w: Worker, ficheros: Sequence[str]) -> List[str]:
    """Ficheros que caen en `forbidden_files` o fuera de `allowed_files`."""
    fuera: List[str] = []
    for ruta in ficheros:
        if any(matches(ruta, p) for p in w.forbidden):
            fuera.append(f"{ruta} (prohibido)")
        elif not any(matches(ruta, p) for p in w.allowed):
            fuera.append(f"{ruta} (fuera de allowed_files)")
    return fuera


def check_one(w: Worker, comun: Path) -> int:
    """Comprueba un trabajador. Devuelve 0 correcto, 1 se sale del alcance, 2 sin estado/worktree."""
    destino = state_path(comun, w) / "state.json"
    estado: Any = {}
    problema = ""
    try:
        estado = json.loads(destino.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        problema = "sin estado (¿se ejecutó `start --execute`?)"
    carpeta = Path(str(estado.get("worktree", ""))) if isinstance(estado, dict) else Path("")
    if not problema and not carpeta.is_dir():
        problema = f"no existe el worktree {carpeta.as_posix()}"
    cambiados = changed_files(carpeta, str(estado.get("base_sha", ""))) if not problema else Err(problema)
    codigo = 2
    if isinstance(cambiados, Err):
        print(f"  ⚠️  {w.ident}: {cambiados.message}")
    else:
        fuera = violations(w, cambiados.value)
        print(f"  {'✅' if not fuera else '❌'} {w.ident}: {len(cambiados.value)} fichero(s) cambiado(s)")
        for linea in fuera:
            print(f"       ↳ {linea}")
        codigo = 1 if fuera else 0
    return codigo


def cmd_check(plan: Plan, inicio: Path) -> int:
    """Comprueba el alcance de todos los trabajadores."""
    ubicacion = repo_root(inicio)
    codigo = 2
    if isinstance(ubicacion, Err):
        print(f"❌ {ubicacion.message}")
    else:
        resultados = [check_one(w, ubicacion.value[1]) for w in plan.workers]
        codigo = 1 if 1 in resultados else (2 if 2 in resultados else 0)
        print("---")
        print({0: "✅ Todos dentro de su alcance.", 1: "❌ Hay ficheros fuera de alcance: no hagas merge sin revisarlos.",
               2: "⚠️  Algún trabajador no se pudo comprobar."}[codigo])
    return codigo


def clean_one(w: Worker, comun: Path, ejecutar: bool) -> str:
    """Retira el worktree de un trabajador. Devuelve un error o cadena vacía."""
    destino = state_path(comun, w)
    error = ""
    try:
        carpeta = str(json.loads((destino / "state.json").read_text(encoding="utf-8"))["worktree"])
    except (OSError, ValueError, KeyError):
        carpeta = ""
        error = "sin estado"
    if not error and not ejecutar:
        print(f"  (simulación) git worktree remove {carpeta}")
    elif not error:
        quitado = git(["worktree", "remove", carpeta], comun.parent)
        error = quitado.message if isinstance(quitado, Err) else ""
    if ejecutar and not error:
        for fichero in destino.glob("*"):
            fichero.unlink()
        destino.rmdir()
        print(f"  ✅ {w.ident}: worktree retirado. La rama {w.branch} sigue; bórrala con `git branch -d {w.branch}` tras el merge.")
    return error


def cmd_clean(plan: Plan, inicio: Path, ejecutar: bool) -> int:
    """Retira los worktrees creados por `start`."""
    ubicacion = repo_root(inicio)
    codigo = 2
    if isinstance(ubicacion, Err):
        print(f"❌ {ubicacion.message}")
    else:
        codigo = 0
        for w in plan.workers:
            error = clean_one(w, ubicacion.value[1], ejecutar)
            if error:
                print(f"  ⚠️  {w.ident}: {error}")
                codigo = 1
        print("ℹ️  Añade --execute para retirarlos de verdad." if not ejecutar else "---")
    return codigo


def parse_args(argv: Optional[Sequence[str]]) -> argparse.Namespace:
    """Argumentos de línea de comandos."""
    parser = argparse.ArgumentParser(description="Orquestación multiagente opcional con git worktree.")
    sub = parser.add_subparsers(dest="command", required=True)
    for nombre, ayuda in (("plan", "valida el plan"), ("start", "crea los worktrees"),
                          ("check", "comprueba el alcance"), ("clean", "retira los worktrees")):
        p = sub.add_parser(nombre, help=ayuda)
        p.add_argument("file", help="plan en JSON")
        p.add_argument("--repo", default=".", help="carpeta dentro del repositorio (por defecto, la actual)")
        if nombre in ("start", "clean"):
            p.add_argument("--execute", action="store_true", help="hacerlo de verdad (por defecto solo se simula)")
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Punto de entrada."""
    configure_output()
    args = parse_args(argv)
    plan = load_plan(Path(args.file))
    inicio = Path(args.repo)
    ejecutar = bool(getattr(args, "execute", False))
    codigo = 2
    if isinstance(plan, Err):
        print(f"❌ {plan.message}")
    elif args.command == "plan":
        codigo = cmd_plan(plan.value)
    elif args.command == "start":
        codigo = cmd_start(plan.value, inicio, ejecutar)
    elif args.command == "check":
        codigo = cmd_check(plan.value, inicio)
    else:
        codigo = cmd_clean(plan.value, inicio, ejecutar)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
