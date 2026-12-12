#!/usr/bin/env python3
# =============================================================================
# dbv-specs-ops — Documentation Audit
# Copyright (c) 2026 David Bueno Vallejo
# Licensed under the MIT License. See LICENSE for details.
# Built with dbv-specs-ops · https://github.com/davidbuenov/dbv-specs-ops
# =============================================================================
"""Comprobaciones deterministas de la documentación. Solo librería estándar (Python 3.8+).

La documentación es lo primero que se desincroniza con el código. Este script cubre la parte que se
puede comprobar sin criterio; que lo escrito sea correcto lo revisa la IA en `/ship` y
`docs/REVIEW.md` (ver «Documentación» en `<coding_standards>` de `MASTER_PROMPT.md`).

  1. Enlaces rotos: los enlaces relativos de los `.md` (en línea `[t](ruta)` y de referencia
     `[t]: ruta`) deben apuntar a un fichero o carpeta que exista. No se comprueban los anclajes
     (`#seccion`), las URL ni los enlaces dentro de bloques de código.                      → error
  2. Funciones y clases públicas de Python sin docstring (con `ast`; se omiten los tests).    → aviso
  3. Con `--changed`: cambios de código sin ningún cambio en documentación (CHANGELOG, README
     o `docs/`). Es una heurística: avisa, no decide.                                         → aviso
  4. En un proyecto con el framework en `dbv-specs-ops/`: el CHANGELOG y el README de la raíz son
     del proyecto y los de `dbv-specs-ops/`, del framework. Avisa si están mezclados.          → aviso

Se omiten `node_modules`, `.git`, `target`, `dist`, entornos virtuales y las plantillas
(`templates/`, `*.template.md`), cuyos enlaces son marcadores.

Códigos de salida: 0 = sin errores; 1 = errores (o avisos con --strict); 2 = uso/entorno.
"""

from __future__ import annotations

import argparse
import ast
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import List, NamedTuple, Optional, Sequence, Set, Union
from urllib.parse import unquote

SKIP_DIRS = {".git", "node_modules", "target", "dist", "build", "venv", ".venv", "__pycache__",
             ".tox", ".mypy_cache", "vendor", "templates"}
CODE_EXTENSIONS = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".rs", ".go", ".java", ".cs", ".c", ".cpp", ".h"}
DOC_NAMES = ("CHANGELOG", "README")
MAX_FILE_BYTES = 2_000_000
INLINE_LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")
REFERENCE_LINK_RE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s+.*)?$")
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
EXTERNAL_RE = re.compile(r"^(?:[A-Za-z][A-Za-z0-9+.-]*:|//|#)")
FRAMEWORK_TITLE_RE = re.compile(r"^#\s.*dbv-specs-ops\s*$", re.IGNORECASE | re.MULTILINE)
RELEASE_HEADING_RE = re.compile(r"^##\s*\[(v?\d[^\]]*)\]\s*[-—–]\s*(\d{4}-\d{2}-\d{2})", re.MULTILINE)
# Lo que es del proyecto dentro de `dbv-specs-ops/`; el resto de esa carpeta lo mantiene el framework.
PROJECT_FILES = {"docs/SPECIFICATIONS.md", "docs/ARCHITECTURE.md", "docs/DESIGN.md", "docs/IA.md", "docs/IA.en.md", "task.md",
                 "memory.md", "memory.archive.md", "walkthrough.md", "implementation_plan.md", "project.config.md"}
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
            resultado: Result = Err(f"{path.name}: demasiado grande para analizarlo")
        else:
            resultado = Ok(path.read_text(encoding="utf-8", errors="replace"))
    except OSError as exc:
        resultado = Err(f"{path.name}: no se pudo leer ({exc.strerror or exc})")
    return resultado


def run_git(root: Path, command: Sequence[str]) -> Result:
    """Ejecuta `git -C root <command>`; devuelve su salida o el primer mensaje de error."""
    try:
        proc = subprocess.run(["git", "-C", str(root), *command], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", check=False, timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        resultado: Result = Err(f"git no disponible ({type(exc).__name__})")
    else:
        lineas = [linea for linea in proc.stderr.splitlines() if linea.strip()]
        resultado = Ok(proc.stdout) if proc.returncode == 0 else Err(lineas[0] if lineas else "git devolvió un error")
    return resultado


def find_root(explicit: Optional[str]) -> Path:
    """`--root`, o la raíz del repositorio git, o el directorio actual."""
    raiz = Path(explicit).resolve() if explicit else Path.cwd()
    if not explicit:
        arriba = run_git(raiz, ["rev-parse", "--show-toplevel"])
        if isinstance(arriba, Ok) and arriba.value.strip():
            raiz = Path(arriba.value.strip())
    return raiz


def shown(path: Path, root: Path) -> str:
    """Ruta relativa a la raíz, con `/`."""
    try:
        texto = path.relative_to(root).as_posix()
    except ValueError:
        texto = path.as_posix()
    return texto


def is_template(path: Path) -> bool:
    """Plantillas: sus enlaces y funciones son marcadores, no documentación real."""
    return path.name.endswith(".template.md") or ".template." in path.name


def walk_files(root: Path, suffixes: Set[str]) -> List[Path]:
    """Ficheros con esas extensiones, sin entrar en las carpetas omitidas."""
    encontrados: List[Path] = []
    for carpeta, subcarpetas, ficheros in os.walk(root):
        subcarpetas[:] = sorted(d for d in subcarpetas if d not in SKIP_DIRS)
        encontrados.extend(Path(carpeta) / f for f in sorted(ficheros) if Path(f).suffix.lower() in suffixes and not is_template(Path(f)))
    return encontrados


def changed_files(root: Path) -> Result:
    """Ficheros modificados respecto a HEAD y los nuevos sin seguimiento (rutas absolutas)."""
    dentro = run_git(root, ["rev-parse", "--is-inside-work-tree"])
    if isinstance(dentro, Err):
        return Err("no se pudo consultar git: " + dentro.message)
    nombres: List[str] = []
    resultado: Result = Ok("")
    for comando in (["diff", "--name-only", "HEAD"], ["ls-files", "--others", "--exclude-standard"]):
        salida = run_git(root, comando)
        if isinstance(salida, Err):
            resultado = Err("no se pudo consultar git: " + salida.message)
            break
        nombres.extend(linea for linea in salida.value.splitlines() if linea.strip())
    return resultado if isinstance(resultado, Err) else Ok("\n".join(sorted(set(nombres))))


# --------------------------------------------------------------------------- 1. enlaces


def link_targets(text: str) -> List[tuple]:
    """(línea, destino) de los enlaces de un `.md`, sin los de bloques de código ni los de `código en línea`."""
    destinos: List[tuple] = []
    valla = ""
    for numero, linea in enumerate(text.splitlines(), start=1):
        abre = FENCE_RE.match(linea)
        if abre and not valla:
            valla = abre.group(1)[0]
            continue
        if abre and valla and abre.group(1)[0] == valla and linea.strip().strip(valla) == "":
            valla = ""
            continue
        if valla:
            continue
        limpia = INLINE_CODE_RE.sub("", linea)
        destinos.extend((numero, d) for d in inline_destinations(limpia))
        referencia = REFERENCE_LINK_RE.match(limpia)
        if referencia:
            destinos.append((numero, referencia.group(1)))
    return destinos


def inline_destinations(linea: str) -> List[str]:
    """Destinos de los enlaces en línea `[texto](destino)` y de las imágenes de una línea."""
    return INLINE_LINK_RE.findall(linea)


def link_exists(destino: str, origen: Path, root: Path) -> bool:
    """¿Existe el fichero o carpeta al que apunta un enlace relativo? Ignora `#ancla` y `?consulta`."""
    ruta = unquote(re.split(r"[#?]", destino, maxsplit=1)[0])
    existe = True
    if ruta:
        base = root if ruta.startswith("/") else origen.parent
        candidato = (base / ruta.lstrip("/")).resolve()
        existe = candidato.exists()
    return existe


def is_framework_file(path: Path, root: Path) -> bool:
    """True si el fichero es del framework instalado en `dbv-specs-ops/` de un proyecto, que no tiene que arreglarlo."""
    partes = Path(shown(path, root)).parts
    instalado = (root / "dbv-specs-ops" / "docs" / "MASTER_PROMPT.md").is_file()
    dentro = instalado and len(partes) > 1 and partes[0] == "dbv-specs-ops"
    return dentro and partes[1] != "tasks" and "/".join(partes[1:]) not in PROJECT_FILES


def check_links(files: Sequence[Path], root: Path) -> List[Finding]:
    """Enlaces relativos rotos en los Markdown dados; los de ficheros del framework instalado solo avisan."""
    hallazgos: List[Finding] = []
    for fichero in files:
        leido = read_text(fichero)
        if isinstance(leido, Err):
            hallazgos.append(Finding("warn", leido.message))
            continue
        for numero, destino in link_targets(leido.value):
            if EXTERNAL_RE.match(destino):
                continue
            if not link_exists(destino, fichero, root):
                ajeno = is_framework_file(fichero, root)
                hallazgos.append(Finding("warn" if ajeno else "error",
                                         f"{shown(fichero, root)}:{numero}: enlace roto → {destino}"
                                         + (" (fichero del framework: no bloquea)" if ajeno else "")))
    return hallazgos


# --------------------------------------------------------------------------- 2. docstrings


def is_test_file(path: Path) -> bool:
    """Los tests no se exigen documentados."""
    return path.name.startswith("test_") or path.name.endswith("_test.py") or path.name == "conftest.py" or "tests" in path.parts


def missing_docstrings(tree: ast.AST) -> List[tuple]:
    """(línea, nombre) de las funciones y clases públicas sin docstring (módulo y métodos de clases públicas).

    Las clases que son solo registros de datos (sin métodos) no lo necesitan.
    """
    faltan: List[tuple] = []
    pendientes = [n for n in getattr(tree, "body", [])]
    while pendientes:
        nodo = pendientes.pop(0)
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not nodo.name.startswith("_"):
            tiene_metodos = isinstance(nodo, ast.ClassDef) and any(
                isinstance(hijo, (ast.FunctionDef, ast.AsyncFunctionDef)) for hijo in nodo.body)
            exigible = not isinstance(nodo, ast.ClassDef) or tiene_metodos  # un registro de datos no necesita docstring
            if exigible and ast.get_docstring(nodo) is None:
                faltan.append((nodo.lineno, nodo.name))
            if isinstance(nodo, ast.ClassDef):
                pendientes.extend(nodo.body)
    return sorted(faltan)


def check_docstrings(files: Sequence[Path], root: Path) -> List[Finding]:
    """Avisos de funciones y clases públicas de Python sin docstring."""
    hallazgos: List[Finding] = []
    for fichero in files:
        if is_test_file(fichero):
            continue
        leido = read_text(fichero)
        if isinstance(leido, Err):
            hallazgos.append(Finding("warn", leido.message))
            continue
        try:
            arbol = ast.parse(leido.value)
        except SyntaxError as exc:
            hallazgos.append(Finding("warn", f"{shown(fichero, root)}: no se pudo analizar ({exc.msg})."))
            continue
        for numero, nombre in missing_docstrings(arbol):
            hallazgos.append(Finding("warn", f"{shown(fichero, root)}:{numero}: `{nombre}` es pública y no tiene docstring."))
    return hallazgos


# --------------------------------------------------------------------------- 3. código sin documentación


def check_code_vs_docs(changed: Sequence[Path], root: Path) -> List[Finding]:
    """Heurística: hay código cambiado y ningún cambio en CHANGELOG, README o `docs/`."""
    codigo = [p for p in changed if p.suffix.lower() in CODE_EXTENSIONS and not is_test_file(p)]
    docs = [p for p in changed if p.suffix.lower() == ".md" and (p.name.upper().startswith(DOC_NAMES) or "docs" in p.parts)]
    hallazgos: List[Finding] = []
    if codigo and not docs:
        hallazgos.append(Finding("warn", f"Hay {len(codigo)} fichero(s) de código cambiados y ninguno de documentación "
                                         "(CHANGELOG.md, README.md o docs/). Si cambia el comportamiento, actualízalos; "
                                         "si no, ignora este aviso."))
    return hallazgos


# --------------------------------------------------------------------------- 4. proyecto y framework separados


def text_or_empty(path: Path) -> str:
    """Contenido del fichero, o cadena vacía si no existe o no se puede leer."""
    leido = read_text(path) if path.is_file() else Err("")
    return leido.value if isinstance(leido, Ok) else ""


def is_framework_title(texto: str) -> bool:
    """True si el primer título de nivel 1 es el del propio framework."""
    titulo = next((linea for linea in texto.splitlines() if linea.startswith("# ")), "")
    return bool(FRAMEWORK_TITLE_RE.match(titulo))


def check_ownership(root: Path) -> List[Finding]:
    """La raíz es del proyecto y `dbv-specs-ops/` del framework: avisa si sus CHANGELOG o README se mezclan."""
    carpeta = root / "dbv-specs-ops"
    hallazgos: List[Finding] = []
    if (carpeta / "docs" / "MASTER_PROMPT.md").is_file():
        interno, propio = text_or_empty(carpeta / "CHANGELOG.md"), text_or_empty(root / "CHANGELOG.md")
        if interno and not is_framework_title(interno):
            hallazgos.append(Finding("warn", "dbv-specs-ops/CHANGELOG.md es el historial de tu proyecto: su sitio es "
                                             "CHANGELOG.md en la raíz (docs/UPGRADE_PROMPT.md, v3.3.0)."))
        comunes = sorted(set(RELEASE_HEADING_RE.findall(interno)) & set(RELEASE_HEADING_RE.findall(propio)))
        if comunes:
            versiones = ", ".join(version for version, _ in comunes[:5])
            hallazgos.append(Finding("warn", f"La misma versión ({versiones}) está en CHANGELOG.md y en "
                                             "dbv-specs-ops/CHANGELOG.md: se han mezclado los dos historiales."))
        for nombre in ("CHANGELOG.md", "README.md"):
            if is_framework_title(text_or_empty(root / nombre)):
                hallazgos.append(Finding("warn", f"{nombre} de la raíz es el de dbv-specs-ops, no el de tu proyecto."))
    return hallazgos


# --------------------------------------------------------------------------- main


def parse_args(argv: Optional[Sequence[str]]) -> argparse.Namespace:
    """Argumentos de línea de comandos."""
    parser = argparse.ArgumentParser(description="Audita la documentación: enlaces rotos, docstrings y cambios sin documentar.")
    parser.add_argument("--root", metavar="RAIZ", help="raíz del proyecto (por defecto, la del repo git)")
    parser.add_argument("--changed", action="store_true", help="solo lo que git marca como cambiado (y activa la comprobación 3)")
    parser.add_argument("--strict", action="store_true", help="los avisos también hacen fallar (exit 1)")
    return parser.parse_args(argv)


class Scope(NamedTuple):
    """Qué se audita: los Markdown, los Python y los ficheros cambiados (solo con `--changed`)."""
    markdown: List[Path]
    python: List[Path]
    changed: List[Path]


def select_scope(root: Path, only_changed: bool) -> Union[Scope, Err]:
    """Los ficheros a auditar: todos, o solo los que git marca como cambiados."""
    markdown = walk_files(root, {".md"})
    python = walk_files(root, {".py"})
    resultado: Union[Scope, Err] = Scope(markdown, python, [])
    if only_changed:
        git = changed_files(root)
        if isinstance(git, Err):
            resultado = Err(git.message)
        else:
            cambiados = [root / linea for linea in git.value.splitlines()]
            marcados = {p.resolve() for p in cambiados}
            resultado = Scope([p for p in markdown if p.resolve() in marcados],
                              [p for p in python if p.resolve() in marcados], cambiados)
    return resultado


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Punto de entrada."""
    configure_output()
    args = parse_args(argv)
    root = find_root(args.root)
    if not root.is_dir():
        print(f"❌ La raíz {root} no es un directorio.", file=sys.stderr)
        return 2
    alcance = select_scope(root, args.changed)
    if isinstance(alcance, Err):
        print(f"❌ {alcance.message}", file=sys.stderr)
        return 2
    hallazgos = check_links(alcance.markdown, root) + check_docstrings([p for p in alcance.python if not is_framework_file(p, root)], root) + check_ownership(root)
    if args.changed:
        hallazgos += check_code_vs_docs(alcance.changed, root)
    orden = {"error": 0, "warn": 1, "info": 2}
    for h in sorted(hallazgos, key=lambda x: orden[x.level]):
        print(f"{LEVEL_ICON[h.level]} {h.message}")
    errores = sum(1 for h in hallazgos if h.level == "error")
    avisos = sum(1 for h in hallazgos if h.level == "warn")
    falla = errores > 0 or (args.strict and avisos > 0)
    print(f"{'❌' if falla else '✅'} doc-audit: {len(alcance.markdown)} Markdown y {len(alcance.python)} Python revisados, "
          f"{errores} error(es), {avisos} aviso(s).")
    return 1 if falla else 0


if __name__ == "__main__":
    sys.exit(main())
