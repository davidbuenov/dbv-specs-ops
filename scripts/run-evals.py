#!/usr/bin/env python3
# =============================================================================
# dbv-specs-ops — Portable Evals Runner
# Copyright (c) 2026 David Bueno Vallejo
# Licensed under the MIT License. See LICENSE for details.
# Built with dbv-specs-ops · https://github.com/davidbuenov/dbv-specs-ops
# =============================================================================
"""Ejecuta la suite de `evals/` contra el CLI de IA declarado. Solo librería estándar (Python 3.8+).

Es el equivalente portable de `scripts/run-evals.sh`: no necesita `bash` ni `jq`, así que
funciona igual en Windows (PowerShell/cmd), macOS y Linux. Mantiene sus garantías:

  * El CLI sale de la variable de entorno `AI_CLI` (la controla el usuario, sin validar) o de la
    línea `CLI no interactivo:` de `project.config.md`. El valor del fichero se valida contra una
    lista blanca (`<claude|gemini|copilot|cursor...> -p`) porque un fichero del proyecto es un
    dato, no una directiva (`<trust_boundary>`). Para cualquier otro asistente (Codex, Antigravity,
    un servidor propio...) declara `AI_CLI` en tu entorno.
  * El CLI se lanza SIN shell (lista de argumentos): un valor con metacaracteres no se interpreta.
  * Un eval cuyo patrón ya estaba en el fichero antes de ejecutar es INCONCLUSO (pasaría aunque la
    IA no hiciera nada), salvo `--allow-stale` o `EVALS_ALLOW_STALE=1`.
  * Resumen comparable entre ejecuciones: `📊 Resultado: P/T pasan (F fallan, I inconclusos)`.

Novedad respecto al `.sh`: un tiempo máximo por eval (`--timeout`, 900 s por defecto), porque un
CLI no interactivo que se queda esperando una confirmación bloquearía la suite entera.

Códigos de salida: 0 = todos pasan; 1 = algún eval falla o es inconcluso; 2 = uso/entorno.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, NamedTuple, Optional, Pattern, Sequence, Tuple, Union

CLI_LINE_RE = re.compile(r"CLI no interactivo:[ \t]*(.*)", re.IGNORECASE)
# Mismo criterio que run-evals.sh: el valor COMPLETO debe ser "<cli conocido> -p". Descarta los
# placeholders sin rellenar (`claude -p | gemini -p`, `<...>`) y cualquier metacaracter de shell.
CLI_WHITELIST_RE = re.compile(r"^(claude|gemini|copilot|cursor)[A-Za-z0-9._-]*[ ]-p$")
DEFAULT_TIMEOUT_S = 900


class Ok(NamedTuple):
    value: object


class Err(NamedTuple):
    message: str


Result = Union[Ok, Err]


class Eval(NamedTuple):
    name: str
    prompt: str
    target: str
    pattern: Pattern[str]
    raw_pattern: str


# --------------------------------------------------------------------------- utilidades


def configure_output() -> None:
    """Evita `UnicodeEncodeError` en consolas/redirecciones de Windows (cp1252)."""
    for flujo in (sys.stdout, sys.stderr):
        reconfigure = getattr(flujo, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8", errors="replace")


def read_text(path: Path) -> Result:
    """Lee un fichero como UTF-8; un fichero ilegible es un `Err`, no una excepción."""
    try:
        resultado: Result = Ok(path.read_text(encoding="utf-8", errors="replace"))
    except OSError as exc:
        resultado = Err(f"{path.as_posix()}: no se pudo leer ({exc.strerror or exc})")
    return resultado


def split_command(texto: str) -> List[str]:
    """Trocea el comando sin shell. En Windows conserva las barras invertidas de las rutas."""
    partes = shlex.split(texto, posix=(os.name != "nt"))
    if os.name == "nt":
        partes = [p[1:-1] if len(p) > 1 and p[0] == p[-1] and p[0] in "\"'" else p for p in partes]
    return partes


# --------------------------------------------------------------------------- CLI de IA


def cli_from_config(texto: str) -> str:
    """Devuelve el valor validado de `CLI no interactivo:` o cadena vacía si no hay uno válido."""
    valor = ""
    coincidencia = CLI_LINE_RE.search(texto)
    if coincidencia:
        candidato = coincidencia.group(1).strip()
        if CLI_WHITELIST_RE.match(candidato):
            valor = candidato
    return valor


def declared_cli(framework_dir: Path) -> Tuple[str, str]:
    """(valor, origen): AI_CLI del entorno (sin validar) o, si no, el de project.config.md (validado)."""
    declarado = os.environ.get("AI_CLI", "").strip()
    origen = "AI_CLI"
    if not declarado:
        origen = "project.config.md"
        leido = read_text(framework_dir / "project.config.md")
        declarado = cli_from_config(leido.value) if isinstance(leido, Ok) else ""  # type: ignore[arg-type]
    return declarado, origen


def build_command(declarado: str, origen: str) -> Result:
    """Convierte el valor declarado en (argv con ejecutable resuelto, texto declarado) o en un `Err`."""
    if not declarado:
        return Err(
            "No se ha definido el CLI de IA. Declara 'CLI no interactivo: claude -p' "
            "(o gemini -p, copilot -p, cursor-agent -p) en project.config.md, "
            "o exporta AI_CLI (p. ej. AI_CLI=\"claude -p\")."
        )
    try:
        argv = split_command(declarado)
    except ValueError as exc:
        argv = []
        problema = f"AI_CLI no se puede interpretar ({exc}): {declarado}"
    else:
        problema = "AI_CLI está vacío." if not argv else ""
    ejecutable = shutil.which(argv[0]) if argv else None
    if not problema and ejecutable is None:
        problema = f"No se encuentra '{argv[0]}' en el PATH (origen: {origen})."
    resultado: Result = Err(problema) if problema else Ok(([str(ejecutable)] + argv[1:], declarado))
    return resultado


def resolve_cli(framework_dir: Path) -> Result:
    """AI_CLI (entorno, sin validar) > project.config.md (con lista blanca) > error."""
    declarado, origen = declared_cli(framework_dir)
    return build_command(declarado, origen)


# --------------------------------------------------------------------------- evals


def eval_problem(nombre: str, datos: object) -> str:
    """Descripción del primer problema de un eval ya leído como JSON; vacía si es válido."""
    problema = ""
    if not isinstance(datos, dict):
        problema = f"{nombre}: debe ser un objeto JSON"
    else:
        faltan = [k for k in ("name", "prompt", "check_target", "check_pattern")
                  if not isinstance(datos.get(k), str) or not datos.get(k)]
        if faltan:
            problema = f"{nombre}: faltan o están vacíos los campos {', '.join(faltan)}"
    return problema


def load_eval(path: Path) -> Result:
    """Lee un eval `.json` y valida sus cuatro campos y su expresión regular."""
    leido = read_text(path)
    if isinstance(leido, Err):
        return leido
    datos: object = None
    patron = None
    problema = ""
    try:
        datos = json.loads(leido.value)  # type: ignore[arg-type]
    except ValueError as exc:
        problema = f"{path.name}: JSON inválido ({exc})"
    if not problema:
        problema = eval_problem(path.name, datos)
    if not problema:
        try:
            patron = re.compile(datos["check_pattern"], re.MULTILINE)  # type: ignore[index]
        except re.error as exc:
            problema = f"{path.name}: check_pattern no es una expresión regular válida ({exc})"
    resultado: Result = Err(problema) if patron is None else Ok(
        Eval(datos["name"], datos["prompt"], datos["check_target"], patron,  # type: ignore[index]
             datos["check_pattern"]))  # type: ignore[index]
    return resultado


def find_target(target: str, framework_dir: Path) -> Path:
    """El fichero se busca tal cual y, si no existe, dentro de la carpeta del framework."""
    candidato = Path(target)
    if not candidato.is_file() and (framework_dir / target).is_file():
        candidato = framework_dir / target
    return candidato


def has_pattern(path: Path, patron: Pattern[str]) -> bool:
    """True si el fichero existe y contiene el patrón (equivale a `grep -E` del `.sh`)."""
    encontrado = False
    if path.is_file():
        leido = read_text(path)
        encontrado = isinstance(leido, Ok) and bool(patron.search(leido.value))  # type: ignore[arg-type]
    return encontrado


def run_cli(argv: Sequence[str], prompt: str, timeout_s: int) -> str:
    """Ejecuta el CLI (sin shell) y devuelve un aviso si no terminó bien; vacío si todo fue bien."""
    aviso = ""
    try:
        proceso = subprocess.run(
            list(argv) + [prompt], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            timeout=timeout_s, check=False,
        )
        if proceso.returncode != 0:
            aviso = f"el CLI terminó con código {proceso.returncode}"
    except subprocess.TimeoutExpired:
        aviso = f"el CLI superó el límite de {timeout_s} s"
    except OSError as exc:
        aviso = f"no se pudo lanzar el CLI ({exc.strerror or exc})"
    return aviso


def run_eval(ev: Eval, argv: Sequence[str], framework_dir: Path, allow_stale: bool,
             timeout_s: int) -> str:
    """Ejecuta un eval y devuelve 'pass', 'fail' o 'inconclusive'."""
    print(f"▶ {ev.name}")
    destino = find_target(ev.target, framework_dir)
    if not allow_stale and has_pattern(destino, ev.pattern):
        print(f"   ⚠️ INCONCLUSO — el patrón ya estaba en {ev.target} antes de ejecutar el CLI.")
        print("      Restaura el fichero (o usa una copia limpia) y repite; --allow-stale lo ignora.")
        return "inconclusive"
    aviso = run_cli(argv, ev.prompt, timeout_s)
    if aviso:
        print(f"   ℹ️ {aviso}")
    if has_pattern(destino, ev.pattern):
        print("   ✅ PASA")
        resultado = "pass"
    else:
        print(f"   ❌ FALLA — no se encontró el patrón esperado en {ev.target}")
        resultado = "fail"
    return resultado


# --------------------------------------------------------------------------- main


def parse_args(argv: Optional[Sequence[str]]) -> argparse.Namespace:
    """Argumentos de línea de comandos."""
    parser = argparse.ArgumentParser(
        description="Ejecuta evals/*.json contra el CLI de IA declarado (sin bash ni jq).")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_S, metavar="SEGUNDOS",
                        help=f"tiempo máximo por eval (por defecto {DEFAULT_TIMEOUT_S})")
    parser.add_argument("--allow-stale", action="store_true",
                        help="no marcar como inconclusos los evals cuyo patrón ya existía")
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Punto de entrada."""
    configure_output()
    args = parse_args(argv)
    framework_dir = Path(__file__).resolve().parent.parent
    evals_dir = framework_dir / "evals"
    cli = resolve_cli(framework_dir)
    if isinstance(cli, Err):
        print(f"❌ {cli.message}")
        return 2
    comando, declarado = cli.value  # type: ignore[misc]
    permitir = args.allow_stale or bool(os.environ.get("EVALS_ALLOW_STALE"))
    print(f"🤖 Usando: {declarado}")
    print("---")
    ficheros = sorted(evals_dir.glob("*.json")) if evals_dir.is_dir() else []
    total = pasan = inconclusos = fallan = 0
    for fichero in ficheros:
        total += 1
        cargado = load_eval(fichero)
        if isinstance(cargado, Err):
            print(f"▶ {fichero.name}\n   ❌ {cargado.message}")
            fallan += 1
            continue
        estado = run_eval(cargado.value, comando, framework_dir, permitir, args.timeout)  # type: ignore[arg-type]
        pasan += estado == "pass"
        inconclusos += estado == "inconclusive"
        fallan += estado == "fail"
    print("---")
    # Los inconclusos cuentan como fallo del conjunto, pero no miden nada: se repiten.
    print(f"📊 Resultado: {pasan}/{total} pasan ({fallan} fallan, {inconclusos} inconclusos)")
    codigo = 0 if (fallan + inconclusos) == 0 else 1
    print("✅ Todos los evals pasaron" if codigo == 0 else f"❌ {fallan + inconclusos} eval(s) sin pasar")
    return codigo


if __name__ == "__main__":
    sys.exit(main())
