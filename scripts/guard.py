#!/usr/bin/env python3
# =============================================================================
# dbv-specs-ops — Portable Runtime Guard (hook opcional)
# Copyright (c) 2026 David Bueno Vallejo
# Licensed under the MIT License. See LICENSE for details.
# Built with dbv-specs-ops · https://github.com/davidbuenov/dbv-specs-ops
# =============================================================================
"""Guardarraíl en tiempo de ejecución, opcional. Solo librería estándar (Python 3.8+).

Se registra como hook «antes de usar una herramienta» (PreToolUse) en el asistente que lo soporte
(`docs/GUARDRAILS.md` trae los dos fragmentos de configuración). Lee por la entrada estándar el JSON de
la llamada y, ante una de estas tres cosas, la deniega:

  config     Escribir en la configuración del linter o del pre-commit, en `.git/hooks/`, en los scripts
             de `dbv-specs-ops/scripts/` o en la propia configuración de hooks (la IA no puede quitarse
             el guardarraíl ni «arreglar» un error cambiando el linter).
  no-verify  Ejecutar git saltándose sus hooks: `--no-verify`, `git commit -n` o `git -c core.hooksPath=...`.
             No cuenta lo que va entre comillas (un mensaje de commit puede mencionar la opción).
  secrets    Escribir en un fichero algo con forma de clave privada, clave de AWS, token de GitHub o `sk-...`.

Entiende los dos formatos de entrada sin configurar nada:
  * Claude Code:  {"tool_name": "Write", "tool_input": {...}}      → deniega con salida 2 y motivo en stderr.
  * Antigravity:  {"toolCall": {"name": "write_file", "args": {...}}} → deniega con
                  {"decision": "deny", "reason": "..."} en stdout y salida 0.

Como los nombres de los campos de `args` no están fijados en la documentación de Antigravity, el guardarraíl
no depende de uno concreto: si hay campos con nombre de ruta (`file_path`, `TargetFile`...) compara solo esos
con las rutas protegidas y, si no los hay, examina todas las cadenas. El texto que se sustituye (`old_string`, `Target`)
no cuenta como secreto escrito: quitar una clave de un fichero debe estar permitido.

Falla abierto: si no entiende la entrada, o no puede cargar sus patrones, deja pasar y avisa por stderr
(un guardarraíl roto no debe bloquear tu sesión). Es una red de seguridad, no un límite de seguridad:
una IA decidida puede dar rodeos. Para permitir algo a propósito, define en el entorno del asistente
`DBV_GUARD_ALLOW=config,no-verify,secrets` (o `all`).
"""

from __future__ import annotations

import fnmatch
import importlib.util
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, FrozenSet, List, NamedTuple, Optional, Sequence, Tuple, Union

WRITE_TOOLS = frozenset({"write", "edit", "multiedit", "notebookedit", "write_file", "edit_file"})
COMMAND_TOOLS = frozenset({"bash", "powershell", "run_command"})
PATH_KEY_RE = re.compile(r"(?:path|file|filename|uri)$", re.IGNORECASE)
REPLACED_KEY_RE = re.compile(r"^(?:old|target(?:_?content)?$)", re.IGNORECASE)
QUOTED_RE = re.compile(r"'[^']*'|\"[^\"]*\"")
PROTECTED_NAMES = (
    ".eslintrc*", "eslint.config.*", ".prettierrc*", "prettier.config.*", "biome.json", "biome.jsonc",
    "ruff.toml", ".ruff.toml", ".flake8", ".pylintrc", ".pre-commit-config.yaml",
)
PROTECTED_FRAGMENTS = (
    ".git/hooks/", "dbv-specs-ops/scripts/", ".agents/hooks.json", ".claude/settings.json",
    ".claude/settings.local.json",
)
NO_VERIFY_RE = re.compile(
    r"\bgit\b[^\n;&|]*\b(?:commit|push|merge|rebase|am|cherry-pick)\b[^\n;&|]*--no-verify\b"
    r"|\bgit\b[^\n;&|]*\scommit\s(?:[^\n;&|]*\s)?-[aepqsvz]*n[a-zA-Z]*(?=\s|$)"
    r"|\bgit\b[^\n;&|]*\s-c\s*core\.hookspath=", re.IGNORECASE)
SECRET_LABELS = ("clave privada", "AWS access key", "token de GitHub", "clave tipo sk-")
MAX_STDIN = 5_000_000
MAX_STRINGS = 400
MAX_DEPTH = 8
MAX_PATH_CHARS = 400
MIN_CONTENT_CHARS = 20


class Ok(NamedTuple):
    value: Any


class Err(NamedTuple):
    message: str


Result = Union[Ok, Err]


class Field(NamedTuple):
    key: str
    text: str


class Event(NamedTuple):
    platform: str
    tool: str
    fields: Tuple[Field, ...]


class Verdict(NamedTuple):
    blocked: bool
    reason: str


# --------------------------------------------------------------------------- entrada


def configure_io() -> None:
    """UTF-8 en entrada y salida, también en consolas de Windows."""
    for flujo in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(flujo, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8", errors="replace")


def walk_fields(valor: Any, clave: str = "", profundidad: int = 0) -> List[Field]:
    """Todas las cadenas de un valor JSON con el nombre de su campo, con tope de profundidad y cantidad."""
    encontradas: List[Field] = []
    if isinstance(valor, str):
        encontradas.append(Field(clave, valor))
    elif profundidad < MAX_DEPTH and isinstance(valor, dict):
        for nombre, hijo in valor.items():
            encontradas.extend(walk_fields(hijo, str(nombre), profundidad + 1))
    elif profundidad < MAX_DEPTH and isinstance(valor, list):
        for hijo in valor:
            encontradas.extend(walk_fields(hijo, clave, profundidad + 1))
    return encontradas[:MAX_STRINGS]


def as_args(bruto: Any) -> Any:
    """Antigravity podría entregar `args` ya como objeto o como texto JSON; se acepta cualquiera."""
    resultado = bruto
    if isinstance(bruto, str):
        try:
            resultado = json.loads(bruto)
        except ValueError:
            resultado = bruto
    return resultado


def parse_event(crudo: str) -> Result:
    """Convierte la entrada de cualquiera de las dos plataformas en un `Event`."""
    try:
        datos = json.loads(crudo)
    except ValueError as exc:
        datos = None
        problema = f"la entrada no es JSON ({exc})"
    else:
        problema = "" if isinstance(datos, dict) else "la entrada no es un objeto JSON"
    resultado: Result = Err(problema or "formato de llamada desconocido")
    if isinstance(datos, dict) and isinstance(datos.get("toolCall"), dict):
        llamada = datos["toolCall"]
        resultado = Ok(Event("antigravity", str(llamada.get("name", "")),
                             tuple(walk_fields(as_args(llamada.get("args"))))))
    elif isinstance(datos, dict) and "tool_name" in datos:
        resultado = Ok(Event("claude", str(datos.get("tool_name", "")),
                             tuple(walk_fields(datos.get("tool_input")))))
    return resultado


# --------------------------------------------------------------------------- reglas


def normalize_path(texto: str) -> str:
    """Ruta con barras normales y en minúsculas, para comparar sin depender del sistema."""
    return texto.replace("\\", "/").lower()


def path_texts(campos: Sequence[Field]) -> List[str]:
    """Textos que pueden ser la ruta de destino: los campos con nombre de ruta o, si no hay, todos."""
    rutas = [c.text for c in campos if PATH_KEY_RE.search(c.key)]
    return rutas or [c.text for c in campos]


def written_texts(campos: Sequence[Field]) -> List[str]:
    """Textos que se van a escribir: todos menos el que se sustituye."""
    return [c.text for c in campos if not REPLACED_KEY_RE.search(c.key)]


def protected_reason(cadenas: Sequence[str]) -> str:
    """Motivo si alguna cadena parece una ruta protegida; cadena vacía si no."""
    motivo = ""
    for texto in cadenas:
        if motivo or "\n" in texto or len(texto) > MAX_PATH_CHARS:
            continue
        ruta = normalize_path(texto)
        nombre = ruta.rsplit("/", 1)[-1]
        if any(fnmatch.fnmatch(nombre, patron) for patron in PROTECTED_NAMES):
            motivo = f"«{nombre}» es configuración del linter o del pre-commit"
        elif any(("/" + ruta).find("/" + frag) >= 0 for frag in PROTECTED_FRAGMENTS):
            motivo = f"«{texto}» es una ruta protegida (hooks, scripts del framework o configuración del guardarraíl)"
    return motivo


def no_verify_reason(cadenas: Sequence[str]) -> str:
    """Motivo si un comando se salta los hooks de git."""
    return "el comando se salta los hooks de git (--no-verify, commit -n o core.hooksPath)" if any(
        NO_VERIFY_RE.search(QUOTED_RE.sub("_", texto)) for texto in cadenas) else ""


def load_secret_patterns() -> Result:
    """Reutiliza los patrones de `agent-audit.py` para tener una sola lista de secretos."""
    ruta = Path(__file__).resolve().with_name("agent-audit.py")
    spec = importlib.util.spec_from_file_location("agent_audit_patterns", ruta)
    resultado: Result = Err("no se pudo cargar agent-audit.py")
    if spec is not None and spec.loader is not None:
        try:
            modulo = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(modulo)
            patrones = [(e, p) for e, p in modulo.SECRET_PATTERNS if e in SECRET_LABELS]
            resultado = Ok(patrones) if patrones else Err("agent-audit.py no define patrones de secretos conocidos")
        except (OSError, SyntaxError, AttributeError, ValueError) as exc:
            resultado = Err(f"no se pudo cargar agent-audit.py ({exc})")
    return resultado


def secret_reason(cadenas: Sequence[str], patrones: Sequence[Tuple[str, Any]]) -> str:
    """Motivo si lo que se va a escribir contiene algo con forma de secreto."""
    motivo = ""
    for texto in cadenas:
        if motivo or len(texto) < MIN_CONTENT_CHARS:
            continue
        for etiqueta, patron in patrones:
            if not motivo and patron.search(texto):
                motivo = f"el contenido parece contener un secreto ({etiqueta}); usa una variable de entorno"
    return motivo


def allowed_rules() -> FrozenSet[str]:
    """Reglas que el usuario ha permitido en `DBV_GUARD_ALLOW` (o todas con `all`)."""
    valores = {v.strip().lower() for v in os.environ.get("DBV_GUARD_ALLOW", "").split(",") if v.strip()}
    return frozenset({"config", "no-verify", "secrets"}) if "all" in valores else frozenset(valores)


def decide(evento: Event, permitidas: FrozenSet[str], patrones: Sequence[Tuple[str, Any]]) -> Verdict:
    """Aplica las tres reglas al evento."""
    herramienta = evento.tool.lower()
    motivo = ""
    if herramienta in WRITE_TOOLS:
        motivo = ("" if "config" in permitidas else protected_reason(path_texts(evento.fields)))
        motivo = motivo or ("" if "secrets" in permitidas else secret_reason(written_texts(evento.fields), patrones))
    elif herramienta in COMMAND_TOOLS and "no-verify" not in permitidas:
        motivo = no_verify_reason([c.text for c in evento.fields])
    return Verdict(bool(motivo), motivo)


# --------------------------------------------------------------------------- salida


def emit(evento: Event, veredicto: Verdict) -> int:
    """Responde en el idioma de cada plataforma. Devuelve el código de salida."""
    codigo = 0
    if veredicto.blocked:
        mensaje = f"dbv-guard: {veredicto.reason}. Si es intencionado, pídeselo al usuario (DBV_GUARD_ALLOW)."
        if evento.platform == "antigravity":
            print(json.dumps({"decision": "deny", "reason": mensaje}, ensure_ascii=False))
        else:
            print(mensaje, file=sys.stderr)
            codigo = 2
    return codigo


def main(entrada: Optional[str] = None) -> int:
    """Punto de entrada: falla abierto ante cualquier cosa que no entienda."""
    configure_io()
    crudo = entrada if entrada is not None else sys.stdin.read(MAX_STDIN)
    evento = parse_event(crudo)
    patrones = load_secret_patterns()
    codigo = 0
    if isinstance(evento, Err):
        print(f"dbv-guard: aviso, no se evalúa ({evento.message}).", file=sys.stderr)
    else:
        if isinstance(patrones, Err):
            print(f"dbv-guard: aviso, sin comprobación de secretos ({patrones.message}).", file=sys.stderr)
        lista = [] if isinstance(patrones, Err) else patrones.value
        codigo = emit(evento.value, decide(evento.value, allowed_rules(), lista))
    return codigo


if __name__ == "__main__":
    sys.exit(main())
