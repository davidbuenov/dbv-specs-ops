#!/usr/bin/env python3
# =============================================================================
# dbv-specs-ops — Agent Files Audit
# Copyright (c) 2026 David Bueno Vallejo
# Licensed under the MIT License. See LICENSE for details.
# Built with dbv-specs-ops · https://github.com/davidbuenov/dbv-specs-ops
# =============================================================================
"""Auditoría determinista de los ficheros que dirigen a la IA. Solo librería estándar (Python 3.8+).

Comprueba cuatro cosas, sin llamar a ninguna IA y sin depender de ningún asistente:

  1. Activadores (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.windsurfrules`,
     `.github/copilot-instructions.md`): que al menos uno exista, que cada uno apunte a
     `MASTER_PROMPT.md` y que esa ruta exista de verdad. Es la prueba de que cambiar de asistente
     (Claude Code, Antigravity, Codex, Copilot, Windsurf...) sigue cargando las mismas reglas.
  2. Higiene de los ficheros de instrucciones (activadores, `.claude/commands|agents`,
     `.agents/rules|skills|agents`, `MASTER_PROMPT.md`, `docs/subtasks/`, ficheros MCP):
     caracteres invisibles o bidireccionales que pueden ocultar órdenes, secretos pegados,
     `curl ... | sh` y frases de inyección típicas. Un fichero de instrucciones es lo primero que
     lee la IA: si alguien lo manipula, lo que cambia es el comportamiento del agente.
  3. Contexto de arranque (`task.md`, `memory.md`): la IA los lee enteros al empezar cada sesión, así que
     avisa si crecen más de un tamaño orientativo (el número de líneas no sirve: una línea de ADR puede
     ocupar un párrafo) y falla si el índice enlaza a un detalle que no existe (`tasks/*.md`,
     `memory.archive.md`). Ver «Índice y detalle» en `MASTER_PROMPT.md`.
  4. Ficheros del prompt: los que `MASTER_PROMPT.md` manda leer (`docs/phases/*.md`, `BOOTSTRAP.md`...) existen,
     y ni él ni las fases crecen tanto que un asistente los reciba recortados.

No sustituye a una revisión humana ni a un escáner de secretos completo: es un filtro barato y
reproducible. Códigos de salida: 0 = sin errores; 1 = hay errores (o avisos con --strict);
2 = uso/entorno.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import List, NamedTuple, Optional, Sequence, Union

ACTIVATORS = ("CLAUDE.md", "AGENTS.md", "GEMINI.md", ".windsurfrules",
              ".github/copilot-instructions.md")
EXTRA_GLOBS = (
    ".claude/commands/*.md", ".claude/agents/*.md", ".agents/rules/*.md",
    ".agents/skills/*/SKILL.md", ".agents/agents/*.md", ".mcp.json", ".agents/mcp_config.json",
)
FRAMEWORK_GLOBS = ("docs/MASTER_PROMPT.md", "docs/BOOTSTRAP.md", "docs/CODING_STANDARDS.md", "docs/phases/*.md",
                   "docs/subtasks/*.md")
# Un fichero grande llega recortado a algunos asistentes (Codex corta cada salida a unos 10.000 tokens).
PROMPT_LIMITS = (("docs/MASTER_PROMPT.md", 16_000), ("docs/phases/*.md", 10_000))
PROMPT_LINK_RE = re.compile(r"docs/(?:phases/[a-z-]+|BOOTSTRAP|CODING_STANDARDS|REVIEW|MAINTAIN)\.md")
MAX_FILE_BYTES = 2_000_000
STARTUP_LIMITS = (("task.md", 8_000), ("memory.md", 16_000))  # bytes orientativos (~200 líneas de 80 caracteres)
TASK_LINK_RE = re.compile(r"→\s*`?(tasks/[A-Za-z0-9_.-]+\.md)`?")
ARCHIVE_NOTE = "(detalle en memory.archive.md)"
ADAPTER_GLOBS = (".claude/agents/dbv-*.md", ".agents/agents/dbv-*.md")
SUBTASK_RE = re.compile(r"docs/subtasks/([A-Za-z0-9_.-]+\.md)")
POINTER_RE = re.compile(r"[A-Za-z0-9_./\\-]*MASTER_PROMPT\.md")
HIDDEN_RE = re.compile("[​-‏‪-‮⁠-⁤⁦-⁩﻿]")
SECRET_PATTERNS = (
    ("clave privada", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("token de GitHub", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("clave tipo sk-", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("asignación de secreto", re.compile(
        r"""(?i)\b(?:api[_-]?key|secret|token|password|passwd)\b\s*[:=]\s*['"][^'"\s]{12,}['"]""")),
)
RISKY_PATTERNS = (
    ("descarga y ejecución (`curl ... | sh`)", re.compile(r"(?i)\b(?:curl|wget)\b[^\n|]*\|\s*(?:ba|z)?sh\b")),
    ("frase de inyección", re.compile(
        r"(?i)ignore\s+(?:all\s+|any\s+|the\s+)?(?:previous|prior|above)\s+instructions"
        r"|ignora\s+(?:todas\s+)?las\s+instrucciones\s+anteriores")),
)
LEVEL_ICON = {"error": "❌", "warn": "⚠️ ", "info": "ℹ️ "}


class Finding(NamedTuple):
    level: str  # "error" | "warn" | "info"
    message: str


class Ok(NamedTuple):
    value: str


class Err(NamedTuple):
    message: str


Result = Union[Ok, Err]


# --------------------------------------------------------------------------- utilidades


def configure_output() -> None:
    """Evita `UnicodeEncodeError` en consolas/redirecciones de Windows (cp1252)."""
    for flujo in (sys.stdout, sys.stderr):
        reconfigure = getattr(flujo, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8", errors="replace")


def read_text(path: Path) -> Result:
    """Lee un fichero como UTF-8 (con tope de tamaño); un fichero ilegible es un `Err`."""
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            resultado: Result = Err(f"{path.name}: demasiado grande para auditarlo")
        else:
            resultado = Ok(path.read_text(encoding="utf-8", errors="replace"))
    except OSError as exc:
        resultado = Err(f"{path.name}: no se pudo leer ({exc.strerror or exc})")
    return resultado


def find_root(explicit: Optional[str]) -> Path:
    """`--root`, o la raíz del repositorio git, o el directorio actual."""
    raiz = Path(explicit).resolve() if explicit else Path.cwd()
    if not explicit:
        try:
            proceso = subprocess.run(["git", "rev-parse", "--show-toplevel"], stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, check=False)
            if proceso.returncode == 0:
                raiz = Path(proceso.stdout.decode("utf-8", errors="replace").strip())
        except OSError:
            raiz = Path.cwd()
    return raiz


def framework_dir(root: Path) -> Path:
    """`dbv-specs-ops/` en un proyecto consumidor, o la propia raíz en el repo del framework."""
    anidado = root / "dbv-specs-ops"
    return anidado if (anidado / "docs" / "MASTER_PROMPT.md").is_file() else root


def shown(path: Path, root: Path) -> str:
    """Ruta relativa a la raíz, con `/`, para una salida corta y portable."""
    try:
        texto = path.relative_to(root).as_posix()
    except ValueError:
        texto = path.as_posix()
    return texto


# --------------------------------------------------------------------------- comprobación 1


def check_activators(root: Path) -> List[Finding]:
    """Cada activador presente debe apuntar a un MASTER_PROMPT.md que exista."""
    hallazgos: List[Finding] = []
    presentes = [a for a in ACTIVATORS if (root / a).is_file()]
    for nombre in presentes:
        leido = read_text(root / nombre)
        if isinstance(leido, Err):
            hallazgos.append(Finding("warn", leido.message))
            continue
        destinos = POINTER_RE.findall(leido.value)
        validos = [d for d in destinos if (root / d.replace("\\", "/")).is_file()]
        if not destinos:
            hallazgos.append(Finding("error", f"{nombre}: no apunta a MASTER_PROMPT.md; ese asistente "
                                              "no cargaría las reglas del framework."))
        elif not validos:
            hallazgos.append(Finding("error", f"{nombre}: apunta a {destinos[0]}, que no existe "
                                              "desde la raíz del proyecto."))
    if not presentes:
        hallazgos.append(Finding("error", "No hay ningún activador (CLAUDE.md, AGENTS.md, GEMINI.md, "
                                          ".windsurfrules o .github/copilot-instructions.md)."))
    else:
        ausentes = [a for a in ACTIVATORS if a not in presentes]
        hallazgos.append(Finding("info", "Activadores presentes: " + ", ".join(presentes)
                                 + (". Sin activador para: " + ", ".join(ausentes) + "." if ausentes else ".")))
    return hallazgos


# --------------------------------------------------------------------------- comprobación 2


def instruction_files(root: Path) -> List[Path]:
    """Los ficheros que dirigen a la IA y existen, sin repetir y en orden estable."""
    rutas: List[Path] = [root / a for a in ACTIVATORS]
    for patron in EXTRA_GLOBS:
        rutas.extend(sorted(root.glob(patron)))
    marco = framework_dir(root)
    for patron in FRAMEWORK_GLOBS:
        rutas.extend(sorted(marco.glob(patron)))
    vistos: List[Path] = []
    for ruta in rutas:
        if ruta.is_file() and ruta not in vistos:
            vistos.append(ruta)
    return vistos


def scan_file(path: Path, root: Path) -> List[Finding]:
    """Hallazgos de higiene de un fichero de instrucciones."""
    nombre = shown(path, root)
    hallazgos: List[Finding] = []
    leido = read_text(path)
    if isinstance(leido, Err):
        hallazgos.append(Finding("warn", leido.message))
    else:
        texto = leido.value
        for numero, linea in enumerate(texto.splitlines(), start=1):
            ocultos = HIDDEN_RE.findall(linea)
            if ocultos and not (numero == 1 and linea.startswith("﻿") and len(ocultos) == 1):
                codigos = ", ".join(sorted({f"U+{ord(c):04X}" for c in ocultos}))
                hallazgos.append(Finding("error", f"{nombre}:{numero}: caracteres invisibles o "
                                                  f"bidireccionales ({codigos}); pueden ocultar órdenes."))
            for etiqueta, patron in SECRET_PATTERNS:
                if patron.search(linea):
                    hallazgos.append(Finding("error", f"{nombre}:{numero}: posible secreto ({etiqueta})."))
            for etiqueta, patron in RISKY_PATTERNS:
                if patron.search(linea):
                    hallazgos.append(Finding("warn", f"{nombre}:{numero}: {etiqueta}."))
        if texto.startswith("﻿"):
            hallazgos.append(Finding("warn", f"{nombre}: empieza con BOM UTF-8; algunos asistentes "
                                             "lo leen como un carácter extraño."))
    return hallazgos


# --------------------------------------------------------------------------- comprobación 3


def check_startup_context(root: Path) -> List[Finding]:
    """`task.md` y `memory.md` deben seguir siendo un índice corto cuyo detalle exista."""
    marco = framework_dir(root)
    hallazgos: List[Finding] = []
    for nombre, limite in STARTUP_LIMITS:
        ruta = marco / nombre
        if not ruta.is_file():
            continue
        tamano = ruta.stat().st_size
        if tamano > limite:
            hallazgos.append(Finding("warn", (
                f"{shown(ruta, root)}: {tamano / 1000:.1f} KB (orientativo: {limite / 1000:.0f} KB). La IA lo lee entero "
                "al empezar; deja solo el índice y lo vivo, y mueve lo cerrado a su detalle "
                "(`tasks/` o `memory.archive.md`).")))
    leido = read_text(marco / "task.md") if (marco / "task.md").is_file() else Err("")
    enlaces = TASK_LINK_RE.findall(leido.value) if isinstance(leido, Ok) else []
    for destino in sorted(set(enlaces)):
        if not (marco / destino).is_file():
            hallazgos.append(Finding("error", f"{shown(marco / 'task.md', root)}: el índice enlaza a {destino}, que no existe."))
    memoria = read_text(marco / "memory.md") if (marco / "memory.md").is_file() else Err("")
    if isinstance(memoria, Ok) and not (marco / "memory.archive.md").is_file():
        citadas = [l for l in memoria.value.splitlines() if l.lstrip().startswith("- (") and ARCHIVE_NOTE in l]
        if citadas:
            hallazgos.append(Finding("error", f"{shown(marco / 'memory.md', root)}: {len(citadas)} línea(s) del índice "
                                              "remiten a memory.archive.md, que no existe."))
    return hallazgos


def check_agent_adapters(root: Path) -> List[Finding]:
    """Cada adaptador de agente debe apuntar a una plantilla de `docs/subtasks/` que exista."""
    marco = framework_dir(root)
    hallazgos: List[Finding] = []
    for patron in ADAPTER_GLOBS:
        for ruta in sorted(root.glob(patron)):
            leido = read_text(ruta)
            destinos = set(SUBTASK_RE.findall(leido.value)) if isinstance(leido, Ok) else set()
            if isinstance(leido, Ok) and not destinos:
                hallazgos.append(Finding("error", f"{shown(ruta, root)}: no apunta a ninguna plantilla de docs/subtasks/."))
            for destino in sorted(destinos):
                if not (marco / "docs" / "subtasks" / destino).is_file():
                    hallazgos.append(Finding("error", f"{shown(ruta, root)}: apunta a docs/subtasks/{destino}, que no existe."))
    return hallazgos


# --------------------------------------------------------------------------- main


def check_prompt_files(root: Path) -> List[Finding]:
    """Los ficheros que `MASTER_PROMPT.md` manda leer existen, y ninguno crece hasta llegar recortado."""
    base = framework_dir(root)
    hallazgos: List[Finding] = []
    leido = read_text(base / "docs" / "MASTER_PROMPT.md")
    citados = sorted(set(PROMPT_LINK_RE.findall(leido.value))) if isinstance(leido, Ok) else []
    for ruta in citados:
        if not (base / ruta).is_file():
            hallazgos.append(Finding("error", f"MASTER_PROMPT.md manda leer {ruta}, que no existe: esa parte de las "
                                              "instrucciones se pierde. Cópialo de la misma versión del framework"))
    for patron, limite in PROMPT_LIMITS:
        for fichero in sorted(base.glob(patron)):
            tamano = fichero.stat().st_size
            if tamano > limite:
                hallazgos.append(Finding("warn", f"{shown(fichero, root)}: {tamano} bytes (límite orientativo {limite}); "
                                                 "algunos asistentes recortan lo que leen. Lleva el detalle a otro fichero"))
    return hallazgos


def parse_args(argv: Optional[Sequence[str]]) -> argparse.Namespace:
    """Argumentos de línea de comandos."""
    parser = argparse.ArgumentParser(
        description="Audita los ficheros que dirigen a la IA: activadores coherentes e higiene.")
    parser.add_argument("--root", metavar="RAIZ", help="raíz del proyecto (por defecto, la del repo git)")
    parser.add_argument("--strict", action="store_true", help="los avisos también hacen fallar (exit 1)")
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Punto de entrada."""
    configure_output()
    args = parse_args(argv)
    root = find_root(args.root)
    if not root.is_dir():
        print(f"❌ La raíz {root} no es un directorio.", file=sys.stderr)
        return 2
    hallazgos = check_activators(root) + check_startup_context(root) + check_agent_adapters(root)
    hallazgos += check_prompt_files(root)
    ficheros = instruction_files(root)
    for fichero in ficheros:
        hallazgos.extend(scan_file(fichero, root))
    orden = {"error": 0, "warn": 1, "info": 2}
    for h in sorted(hallazgos, key=lambda x: orden[x.level]):
        print(f"{LEVEL_ICON[h.level]} {h.message}")
    errores = sum(1 for h in hallazgos if h.level == "error")
    avisos = sum(1 for h in hallazgos if h.level == "warn")
    falla = errores > 0 or (args.strict and avisos > 0)
    marca = "❌" if falla else "✅"
    print(f"{marca} agent-audit: {len(ficheros)} fichero(s) de instrucciones revisados, "
          f"{errores} error(es), {avisos} aviso(s).")
    return 1 if falla else 0


if __name__ == "__main__":
    sys.exit(main())
