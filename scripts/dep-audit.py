#!/usr/bin/env python3
# =============================================================================
# dbv-specs-ops — Dependency Currency Audit
# Copyright (c) 2026 David Bueno Vallejo
# Licensed under the MIT License. See LICENSE for details.
# Built with dbv-specs-ops · https://github.com/davidbuenov/dbv-specs-ops
# =============================================================================
"""Auditoría de vigencia de las dependencias de un proyecto. Solo librería estándar (Python 3.8+).

Un asistente escribe con lo que aprendió en su entrenamiento: versiones y APIs que pueden estar
desfasadas, y nombres de paquete que a veces ni existen. Este script es la parte determinista de la
puerta de vigencia (`docs/FRESHNESS.md`); la parte que necesita criterio (¿esta API sigue vigente?) la
hace la IA contra la documentación oficial.

Lee los manifiestos del proyecto (`package.json`, `requirements*.txt`, y con Python 3.11+ también
`pyproject.toml` y `Cargo.toml`) y avisa de:

  - dependencias sin versión fijada (`*`, `latest`, vacía);
  - dependencias cuya versión mayor no coincide con la de «Versiones objetivo» de `project.config.md`;
  - con `--online`, versiones mayores por detrás de la última publicada (npm y PyPI) y paquetes que
    no existen en el registro (nombres inventados, el riesgo de *slopsquatting*).

Sin `--online` no abre ninguna conexión. Con `--online` solo consulta `registry.npmjs.org` y `pypi.org`
por HTTPS con verificación de certificado; lo que devuelven se trata como datos. Los nombres que salen
de un manifiesto se validan antes de formar una URL.

Códigos de salida: 0 = sin errores; 1 = avisos con --strict; 2 = uso/entorno.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple, Union

try:  # Python 3.11+
    import tomllib  # type: ignore[import-not-found]
except ImportError:  # pragma: no cover - depende de la versión de Python
    tomllib = None  # type: ignore[assignment]

SKIP_DIRS = {".git", "node_modules", "target", "dist", "build", "venv", ".venv", "__pycache__",
             "dbv-specs-ops", ".tox", ".mypy_cache", "vendor"}
MAX_DEPTH = 2
MAX_FILE_BYTES = 2_000_000
MAX_ONLINE = 60
MAX_RESPONSE_BYTES = 1_000_000
ONLINE_TIMEOUT = 10
NAME_RE = re.compile(r"^[@A-Za-z0-9][A-Za-z0-9._/-]{0,213}$")
REQ_RE = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*(?:\[[^\]]*\])?\s*(.*?)\s*(?:;.*)?$")
VERSION_RE = re.compile(r"(\d+)(?:\.(\d+))?")
UNPINNED = {"", "*", "latest", "x", "next"}
NOT_A_VERSION_PREFIXES = ("git", "http", "file:", "link:", "workspace:", "npm:", "github:", "path", "/", ".", "~/")
LEVEL_ICON = {"error": "❌", "warn": "⚠️ ", "info": "ℹ️ "}


class Finding(NamedTuple):
    level: str  # "error" | "warn" | "info"
    message: str


class Dep(NamedTuple):
    ecosystem: str  # "npm" | "pypi" | "cargo"
    name: str
    spec: str
    source: str  # fichero del que sale, relativo a la raíz


class Ok(NamedTuple):
    value: object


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


def shown(path: Path, root: Path) -> str:
    """Ruta relativa a la raíz, con `/`."""
    try:
        texto = path.relative_to(root).as_posix()
    except ValueError:
        texto = path.as_posix()
    return texto


def normalize(ecosystem: str, name: str) -> str:
    """Nombre canónico para comparar (PyPI ignora mayúsculas y `-`/`_`/`.`)."""
    limpio = name.strip().lower()
    return re.sub(r"[-_.]+", "-", limpio) if ecosystem == "pypi" else limpio


def find_manifests(root: Path) -> List[Path]:
    """Manifiestos a profundidad limitada, sin entrar en dependencias instaladas ni en el framework."""
    encontrados: List[Path] = []
    base_depth = len(root.parts)
    for carpeta, subcarpetas, ficheros in os.walk(root):
        subcarpetas[:] = sorted(d for d in subcarpetas if d not in SKIP_DIRS)
        if len(Path(carpeta).parts) - base_depth >= MAX_DEPTH:
            subcarpetas[:] = []
        for fichero in sorted(ficheros):
            if fichero in ("package.json", "pyproject.toml", "Cargo.toml") or re.fullmatch(r"requirements[\w.-]*\.txt", fichero):
                encontrados.append(Path(carpeta) / fichero)
    return encontrados


# --------------------------------------------------------------------------- lectura de manifiestos


def parse_package_json(text: str) -> List[Tuple[str, str]]:
    """(nombre, versión) de `dependencies`, `devDependencies` y `optionalDependencies`."""
    pares: List[Tuple[str, str]] = []
    try:
        datos = json.loads(text)
    except ValueError:
        datos = None
    if isinstance(datos, dict):
        for seccion in ("dependencies", "devDependencies", "optionalDependencies"):
            bloque = datos.get(seccion)
            if isinstance(bloque, dict):
                pares.extend((str(n), str(v)) for n, v in bloque.items())
    return pares


def parse_requirements(text: str) -> List[Tuple[str, str]]:
    """(nombre, versión) de un `requirements.txt` (sin opciones `-r`/`-e` ni URLs)."""
    pares: List[Tuple[str, str]] = []
    for linea in text.splitlines():
        limpia = linea.split(" #", 1)[0].strip()
        if not limpia or limpia.startswith(("#", "-")) or "://" in limpia:
            continue
        coincide = REQ_RE.match(limpia)
        if coincide:
            pares.append((coincide.group(1), coincide.group(2)))
    return pares


def parse_pyproject(data: Dict[str, object]) -> List[Tuple[str, str]]:
    """(nombre, versión) de `[project]` (PEP 621) y de `[tool.poetry]`."""
    pares: List[Tuple[str, str]] = []
    proyecto = data.get("project")
    if isinstance(proyecto, dict):
        listas = [proyecto.get("dependencies")]
        opcionales = proyecto.get("optional-dependencies")
        if isinstance(opcionales, dict):
            listas.extend(opcionales.values())
        for lista in listas:
            for requisito in lista if isinstance(lista, list) else []:
                coincide = REQ_RE.match(str(requisito))
                if coincide:
                    pares.append((coincide.group(1), coincide.group(2)))
    poetry = data.get("tool", {}).get("poetry") if isinstance(data.get("tool"), dict) else None
    if isinstance(poetry, dict):
        for seccion in ("dependencies", "dev-dependencies"):
            bloque = poetry.get(seccion)
            for nombre, valor in (bloque.items() if isinstance(bloque, dict) else []):
                version = valor if isinstance(valor, str) else (valor.get("version", "") if isinstance(valor, dict) else "")
                if nombre.lower() != "python":
                    pares.append((str(nombre), str(version)))
    return pares


def parse_cargo(data: Dict[str, object]) -> List[Tuple[str, str]]:
    """(nombre, versión) de `[dependencies]`, `[dev-dependencies]` y `[build-dependencies]`.

    Se omiten las dependencias por ruta o git sin versión: no hay nada que comparar.
    """
    pares: List[Tuple[str, str]] = []
    for seccion in ("dependencies", "dev-dependencies", "build-dependencies"):
        bloque = data.get(seccion)
        for nombre, valor in (bloque.items() if isinstance(bloque, dict) else []):
            if isinstance(valor, str):
                pares.append((str(nombre), valor))
            elif isinstance(valor, dict) and "version" in valor:
                pares.append((str(nombre), str(valor["version"])))
    return pares


def load_toml(text: str) -> Optional[Dict[str, object]]:
    """Parsea TOML si el intérprete lo permite; `None` si no hay `tomllib` o el fichero no es válido."""
    datos: Optional[Dict[str, object]] = None
    if tomllib is not None:
        try:
            datos = tomllib.loads(text)
        except ValueError:
            datos = None
    return datos


def read_manifest(path: Path, root: Path) -> Tuple[List[Dep], List[Finding]]:
    """Dependencias de un manifiesto y los avisos de lectura."""
    nombre = shown(path, root)
    leido = read_text(path)
    if isinstance(leido, Err):
        return [], [Finding("warn", leido.message)]
    texto = str(leido.value)
    if path.name == "package.json":
        eco, pares, hallazgos = "npm", parse_package_json(texto), []
    elif path.name.startswith("requirements"):
        eco, pares, hallazgos = "pypi", parse_requirements(texto), []
    else:
        datos = load_toml(texto)
        eco = "pypi" if path.name == "pyproject.toml" else "cargo"
        hallazgos = []
        pares = []
        if datos is None:
            motivo = "requiere Python 3.11+ (tomllib)" if tomllib is None else "no es un TOML válido"
            hallazgos.append(Finding("info", f"{nombre}: no se analiza ({motivo})."))
        else:
            pares = parse_pyproject(datos) if eco == "pypi" else parse_cargo(datos)
    return [Dep(eco, n, v.strip(), nombre) for n, v in pares], hallazgos


# --------------------------------------------------------------------------- versiones


def breaking_key(version: str) -> Optional[Tuple[int, ...]]:
    """Nivel que rompe compatibilidad: la mayor, o la menor si la mayor es 0 (`0.12` ≠ `0.13`)."""
    coincide = VERSION_RE.search(version)
    clave: Optional[Tuple[int, ...]] = None
    if coincide:
        mayor = int(coincide.group(1))
        menor = int(coincide.group(2) or 0)
        clave = (0, menor) if mayor == 0 else (mayor,)
    return clave


def is_plain_spec(spec: str) -> bool:
    """¿Es una versión o rango de registro, y no una URL, ruta o alias?"""
    return not spec.lower().startswith(NOT_A_VERSION_PREFIXES)


def load_targets(config: Path) -> Dict[str, str]:
    """`- paquete: versión` de la sección «Versiones objetivo»; ignora los marcadores sin rellenar."""
    objetivos: Dict[str, str] = {}
    leido = read_text(config) if config.is_file() else Err("")
    if isinstance(leido, Ok):
        dentro = False
        for linea in str(leido.value).splitlines():
            if linea.startswith("## "):
                dentro = linea.lower().startswith("## versiones objetivo")
                continue
            coincide = re.match(r"^\s*-\s*`?([^`:<>\[\]]+?)`?\s*:\s*([^<>\[\]\n]+?)\s*(?:<!--.*)?$", linea) if dentro else None
            if coincide and VERSION_RE.search(coincide.group(2)):
                objetivos[coincide.group(1).strip().lower()] = coincide.group(2).strip()
    return objetivos


def offline_findings(dep: Dep, targets: Dict[str, str]) -> List[Finding]:
    """Avisos que no necesitan red: sin versión fijada y desvío respecto de la versión objetivo."""
    hallazgos: List[Finding] = []
    nombre = f"{dep.name} ({dep.source})"
    if dep.spec.lower() in UNPINNED:
        hallazgos.append(Finding("warn", f"{nombre}: sin versión fijada ('{dep.spec or 'vacía'}'); "
                                         "fija una para que la compilación sea reproducible."))
    objetivo = targets.get(normalize(dep.ecosystem, dep.name)) or targets.get(dep.name.lower())
    declarada = breaking_key(dep.spec) if is_plain_spec(dep.spec) else None
    meta = breaking_key(objetivo) if objetivo else None
    if objetivo and declarada and meta and declarada != meta:
        hallazgos.append(Finding("warn", f"{nombre}: declara {dep.spec} y la versión objetivo es {objetivo}."))
    return hallazgos


# --------------------------------------------------------------------------- red (solo con --online)


def registry_url(dep: Dep) -> Optional[str]:
    """URL HTTPS del registro para un paquete, o `None` si el nombre no es seguro o no hay registro."""
    url: Optional[str] = None
    if NAME_RE.match(dep.name) and dep.ecosystem == "npm":
        url = "https://registry.npmjs.org/" + urllib.parse.quote(dep.name, safe="@") + "/latest"
    elif NAME_RE.match(dep.name) and dep.ecosystem == "pypi":
        url = "https://pypi.org/pypi/" + urllib.parse.quote(normalize("pypi", dep.name), safe="") + "/json"
    return url


def latest_from_payload(ecosystem: str, payload: object) -> Optional[str]:
    """Última versión publicada según la respuesta del registro, o `None` si no tiene la forma esperada."""
    version: Optional[str] = None
    if ecosystem == "npm" and isinstance(payload, dict):
        valor = payload.get("version")
        version = valor if isinstance(valor, str) else None
    elif ecosystem == "pypi" and isinstance(payload, dict) and isinstance(payload.get("info"), dict):
        valor = payload["info"].get("version")
        version = valor if isinstance(valor, str) else None
    return version


def fetch_latest(dep: Dep) -> Result:
    """Consulta la última versión. `Ok(None)` significa «el registro dice que no existe» (404)."""
    url = registry_url(dep)
    if url is None:
        return Err("nombre no válido o sin registro")
    try:
        peticion = urllib.request.Request(url, headers={"User-Agent": "dbv-specs-ops-dep-audit", "Accept": "application/json"})
        with urllib.request.urlopen(peticion, timeout=ONLINE_TIMEOUT) as respuesta:  # noqa: S310 (https fijo)
            cuerpo = respuesta.read(MAX_RESPONSE_BYTES + 1)
        resultado: Result = Err("respuesta demasiado grande")
        if len(cuerpo) <= MAX_RESPONSE_BYTES:
            version = latest_from_payload(dep.ecosystem, json.loads(cuerpo.decode("utf-8", errors="replace")))
            resultado = Ok(version) if version else Err("respuesta con una forma inesperada")
    except urllib.error.HTTPError as exc:
        resultado = Ok(None) if exc.code == 404 else Err(f"HTTP {exc.code}")
    except (urllib.error.URLError, OSError, ValueError) as exc:
        resultado = Err(f"sin conexión o respuesta ilegible ({type(exc).__name__})")
    return resultado


def online_findings(deps: Sequence[Dep], fetch=fetch_latest) -> List[Finding]:
    """Versiones mayores por detrás y paquetes inexistentes, para npm y PyPI.

    Cada paquete se consulta una sola vez (con tope de `MAX_ONLINE`), pero se evalúa cada declaración:
    el mismo paquete puede estar en dos manifiestos con versiones distintas.
    """
    hallazgos: List[Finding] = []
    candidatas = [d for d in deps if d.ecosystem in ("npm", "pypi") and is_plain_spec(d.spec)]
    claves = list(dict.fromkeys((d.ecosystem, normalize(d.ecosystem, d.name)) for d in candidatas))
    consultadas = set(claves[:MAX_ONLINE])
    respuestas: Dict[Tuple[str, str], Result] = {}
    for dep in candidatas:
        clave = (dep.ecosystem, normalize(dep.ecosystem, dep.name))
        if clave not in consultadas:
            continue
        nombre = f"{dep.name} ({dep.source})"
        primera = clave not in respuestas
        if primera:
            respuestas[clave] = fetch(dep)
        respuesta = respuestas[clave]
        if isinstance(respuesta, Err):
            if primera:
                hallazgos.append(Finding("info", f"{nombre}: no se pudo consultar el registro ({respuesta.message})."))
        elif respuesta.value is None:
            if primera:
                hallazgos.append(Finding("warn", f"{nombre}: no existe en {dep.ecosystem}. ¿Nombre inventado por la IA? "
                                                 "Compruébalo antes de instalarlo."))
        else:
            ultima = str(respuesta.value)
            declarada, reciente = breaking_key(dep.spec), breaking_key(ultima)
            if declarada and reciente and reciente > declarada:
                hallazgos.append(Finding("warn", f"{nombre}: declara {dep.spec} y la última publicada es {ultima} "
                                                 "(versión incompatible por detrás). Consulta su guía de migración."))
    if len(claves) > MAX_ONLINE:
        hallazgos.append(Finding("info", f"Solo se consultaron {MAX_ONLINE} de {len(claves)} paquetes."))
    return hallazgos


# --------------------------------------------------------------------------- main


def parse_args(argv: Optional[Sequence[str]]) -> argparse.Namespace:
    """Argumentos de línea de comandos."""
    parser = argparse.ArgumentParser(
        description="Audita la vigencia de las dependencias: versión fijada, versión objetivo y (opcional) registro.")
    parser.add_argument("--root", metavar="RAIZ", help="raíz del proyecto (por defecto, la del repo git)")
    parser.add_argument("--online", action="store_true",
                        help="consulta npm y PyPI (HTTPS) para ver versiones mayores por detrás y paquetes inexistentes")
    parser.add_argument("--strict", action="store_true", help="los avisos también hacen fallar (exit 1)")
    return parser.parse_args(argv)


def project_config(root: Path) -> Path:
    """`project.config.md` del proyecto: dentro de `dbv-specs-ops/` o en la raíz (repo del framework)."""
    anidado = root / "dbv-specs-ops" / "project.config.md"
    return anidado if anidado.is_file() else root / "project.config.md"


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Punto de entrada."""
    configure_output()
    args = parse_args(argv)
    root = find_root(args.root)
    if not root.is_dir():
        print(f"❌ La raíz {root} no es un directorio.", file=sys.stderr)
        return 2
    manifiestos = find_manifests(root)
    deps: List[Dep] = []
    hallazgos: List[Finding] = []
    for manifiesto in manifiestos:
        encontradas, avisos = read_manifest(manifiesto, root)
        deps.extend(encontradas)
        hallazgos.extend(avisos)
    objetivos = load_targets(project_config(root))
    for dep in deps:
        hallazgos.extend(offline_findings(dep, objetivos))
    if args.online:
        hallazgos.extend(online_findings(deps))
    orden = {"error": 0, "warn": 1, "info": 2}
    for h in sorted(hallazgos, key=lambda x: orden[x.level]):
        print(f"{LEVEL_ICON[h.level]} {h.message}")
    avisos_n = sum(1 for h in hallazgos if h.level == "warn")
    falla = args.strict and avisos_n > 0
    modo = "con consulta a registros" if args.online else "sin red"
    print(f"{'❌' if falla else '✅'} dep-audit ({modo}): {len(deps)} dependencia(s) en {len(manifiestos)} manifiesto(s), "
          f"{avisos_n} aviso(s).")
    return 1 if falla else 0


if __name__ == "__main__":
    sys.exit(main())
