#!/usr/bin/env python3
# =============================================================================
# dbv-specs-ops — Honest Tests Audit
# Copyright (c) 2026 David Bueno Vallejo
# Licensed under the MIT License. See LICENSE for details.
# Built with dbv-specs-ops · https://github.com/davidbuenov/dbv-specs-ops
# =============================================================================
"""Tests honestos: qué ha cambiado en los tests y en sus controles. Solo librería estándar (Python 3.8+).

Un asistente con prisa por acabar puede poner los tests en verde cambiando los tests. Este script compara
con git y enseña lo que habría que justificar; no decide si está bien o mal:

  - tests borrados, aserciones quitadas o cambiadas, casos de prueba que ya no están y snapshots reescritos;
  - tests que se saltan (`skip`, `xfail`, `.only`...) o que no comprueban nada (`assert True`, sin aserciones);
  - código que se comporta distinto si detecta que lo están probando, y avisos del linter silenciados;
  - cambios en la configuración de linter, cobertura, CI y revisión.

    python dbv-specs-ops/scripts/test-audit.py                 # lo que hay sin confirmar, frente a HEAD
    python dbv-specs-ops/scripts/test-audit.py --base main     # toda la rama
    python dbv-specs-ops/scripts/test-audit.py --prove "python -m pytest -q"

`--prove` demuestra que los tests detectan algo: copia el código anterior a una carpeta temporal, le pone los
tests de ahora y ejecuta el comando. Tienen que fallar ahí y pasar con el código de ahora. Ejecuta el comando
que le des, sin shell: úsalo solo con los tests de tu propio proyecto.

Python se analiza por AST; el resto de lenguajes, por líneas (heurística). No ve los valores esperados que
viven en ficheros de datos o en constantes fuera del test.

Códigos de salida: 0 = nada que justificar o demostrado; 1 = no demostrado, o hallazgos con --strict; 2 = uso/entorno.
"""

from __future__ import annotations

import argparse
import ast
import io
import os
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, NamedTuple, Optional, Sequence, Set, Tuple, Union

FRAMEWORK = "dbv-specs-ops/"
MAX_BYTES = 1_000_000
MAX_SHOWN = 100
DEFAULT_TIMEOUT_S = 600

SOURCE_EXT = (".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".go", ".rs", ".java", ".kt",
              ".cs", ".rb", ".php", ".swift", ".dart", ".c", ".cc", ".cpp", ".h", ".hpp")
TEST_NAME = re.compile(r"^(test_.*|.*_test|.*_spec|conftest|.*[.\-](test|spec|cy)|.*Tests?|.*Spec)$")
TEST_DIR = re.compile(r"(^|/)(tests?|__tests__|spec|e2e|cypress)/", re.I)
SNAPSHOT = re.compile(r"(\.snap$|(^|/)__snapshots__/|\.approved\.\w+$)")
CONTROL = re.compile(
    r"(^|/)(\.github/workflows/.+|\.gitlab-ci\.yml|azure-pipelines\.yml|Jenkinsfile|\.pre-commit-config\.yaml|"
    r"\.husky/.+|\.eslintrc[^/]*|eslint\.config\.\w+|biome\.jsonc?|\.flake8|\.?ruff\.toml|\.pylintrc|mypy\.ini|pytest\.ini|"
    r"tox\.ini|\.coveragerc|codecov\.ya?ml|\.nycrc[^/]*|(jest|vitest|playwright|cypress)\.config\.\w+|clippy\.toml|"
    r"\.golangci\.ya?ml|tsconfig[^/]*\.json|CODEOWNERS|REVIEW\.md|guard\.py)$|(^|/)(\.claude/settings\.json|\.agents/hooks\.json)$")
MIXED_CONTROL = re.compile(r"(^|/)(pyproject\.toml|setup\.cfg|package\.json|Cargo\.toml|Makefile)$")
MIXED_LINE = re.compile(r"test|lint|cover|fail_under|threshold|strict|ignore|xfail|omit|skip|deny|warn", re.I)

SKIP_LINE = re.compile(
    r"\b(it|test|describe|suite|context)\.(skip|only|todo|fixme|failing)\b|\b(xit|xtest|xdescribe|fit|fdescribe)\s*\(|"
    r"#\[ignore|@(Disabled|Ignore)\b|\bt\.Skip|\bSkip\s*=\s*\"|markTestSkipped|\bpending\s*\(")
ASSERT_LINE = re.compile(r"\bexpect\s*\(|\bassert\w*\s*[!(.]|\bAssert\.|\.should\b|\bt\.(Error|Fatal)|\brequire\.\w+\(|\bverify\s*\(")
TEST_DECL = re.compile(
    r"\b(?:it|test)(?:\.\w+)*\s*\(\s*(['\"`])(?P<n>.+?)\1|\bfunc\s+(?P<g>Test\w+)|\bfn\s+(?P<r>\w+)|"
    r"@Test\b(?s:.{0,200}?)\b(?P<j>\w+)\s*\(\s*\)")
SILENCED = re.compile(r"#\s*noqa|#\s*type:\s*ignore|#\s*pylint:\s*disable|eslint-disable|@ts-(?:ignore|expect-error|nocheck)|"
                      r"#\s*pragma:\s*no cover|istanbul ignore|c8 ignore|#!?\[allow\(")
KNOWS_TEST = re.compile(r"PYTEST_CURRENT_TEST|['\"](?:pytest|unittest)['\"]\s+(?:not\s+)?in\s+sys\.modules|JEST_WORKER_ID|"
                        r"import\.meta\.vitest|NODE_ENV\s*[!=]==?\s*['\"]test['\"]|process\.env\.VITEST")
PY_SKIPS = {"skip", "skipif", "skipIf", "skipUnless", "xfail", "expectedFailure", "skipTest", "SkipTest"}
UNITTEST_CHECK = re.compile(r"assert[A-Z]")
PY_CHECKS = {"raises", "warns", "fail", "deprecated_call"}


class Ok(NamedTuple):
    value: Any


class Err(NamedTuple):
    message: str


Result = Union[Ok, Err]


class Change(NamedTuple):
    path: str
    old: Optional[str]  # None = no existía
    new: Optional[str]  # None = se ha borrado


class PyTest(NamedTuple):
    checks: Counter  # clave normalizada -> veces
    shown: Dict[str, str]  # clave -> texto que se enseña
    skipped: bool
    vacuous: str  # motivo, o vacío


# --------------------------------------------------------------------------- git


def git(root: Path, *args: str) -> Result:
    """Ejecuta git y devuelve su salida en bytes."""
    resultado: Result
    try:
        p = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False)
        resultado = Ok(p.stdout) if p.returncode == 0 else Err(p.stderr.decode("utf-8", "replace").strip())
    except OSError as exc:
        resultado = Err(f"no se pudo ejecutar git ({exc.strerror or exc})")
    return resultado


def as_text(datos: Optional[bytes]) -> Optional[str]:
    """Texto de un fichero, o None si no existe, es binario o es demasiado grande."""
    legible = datos is not None and len(datos) <= MAX_BYTES and b"\0" not in datos
    return datos.decode("utf-8", "replace").replace("\r\n", "\n") if legible and datos is not None else None


def blob(root: Path, spec: str) -> Optional[bytes]:
    """Contenido de `ref:ruta` (o `:ruta` en el índice)."""
    salida = git(root, "show", spec)
    return salida.value if isinstance(salida, Ok) else None


def on_disk(root: Path, ruta: str) -> Optional[bytes]:
    """Contenido actual de un fichero, sin seguir enlaces simbólicos."""
    fichero = root / ruta
    return fichero.read_bytes() if fichero.is_file() and not fichero.is_symlink() else None


def changed_files(root: Path, base: str, staged: bool) -> Result:
    """Pares (ruta anterior o vacía, ruta nueva o vacía) de lo que cambia respecto a `base`."""
    salida = git(root, "diff", "--name-status", "-M", "-z", *(["--cached"] if staged else []), base, "--")
    nuevos = git(root, "ls-files", "--others", "--exclude-standard", "-z")
    pares: List[Tuple[str, str]] = []
    if isinstance(salida, Ok):
        campos = salida.value.decode("utf-8", "replace").split("\0")
        i = 0
        while i + 1 < len(campos):
            estado, primera = campos[i][:1], campos[i + 1]
            doble = estado in ("R", "C")
            segunda = campos[i + 2] if doble else primera
            pares.append(("" if estado in ("A", "C") else primera, "" if estado == "D" else segunda))
            i += 3 if doble else 2
        if not staged and isinstance(nuevos, Ok):
            pares += [("", r) for r in nuevos.value.decode("utf-8", "replace").split("\0") if r]
    return Ok(pares) if isinstance(salida, Ok) else salida


def relevant(ruta: str) -> bool:
    """True si el fichero puede decir algo sobre los tests o sus controles."""
    del_framework = ruta.startswith(FRAMEWORK) and not CONTROL.search(ruta)
    return not del_framework and bool(
        ruta.endswith(SOURCE_EXT) or SNAPSHOT.search(ruta) or CONTROL.search(ruta) or MIXED_CONTROL.search(ruta))


def load_changes(root: Path, pares: Sequence[Tuple[str, str]], base: str, staged: bool) -> List[Change]:
    """Contenido anterior y nuevo de los ficheros que interesan."""
    cambios = []
    for vieja, nueva in pares:
        if relevant(nueva or vieja):
            antes = as_text(blob(root, f"{base}:{vieja}")) if vieja else None
            despues = as_text(blob(root, f":{nueva}") if staged else on_disk(root, nueva)) if nueva else None
            cambios.append(Change(nueva or vieja, antes, despues))
    return cambios


# --------------------------------------------------------------------------- análisis


def is_test(ruta: str) -> bool:
    """True si es código de test por su nombre o su carpeta."""
    nombre = ruta.rsplit("/", 1)[-1]
    raiz, punto, _ = nombre.rpartition(".")
    return ruta.endswith(SOURCE_EXT) and bool(punto and TEST_NAME.match(raiz) or TEST_DIR.search(ruta))


def short(texto: str) -> str:
    """Una línea de como mucho 100 caracteres."""
    plano = " ".join(texto.split())
    return plano if len(plano) <= 100 else plano[:97] + "..."


def call_name(nodo: ast.AST) -> str:
    """Último nombre de una llamada o decorador (`self.assertEqual` -> `assertEqual`)."""
    base = nodo.func if isinstance(nodo, ast.Call) else nodo
    return getattr(base, "attr", getattr(base, "id", ""))


def is_check(nodo: ast.AST) -> bool:
    """True si el nodo comprueba algo."""
    nombre = call_name(nodo) if isinstance(nodo, ast.Call) else ""
    return isinstance(nodo, ast.Assert) or nombre.lower().startswith("assert") or nombre in PY_CHECKS


def constant_check(nodo: ast.AST) -> bool:
    """True si la aserción no depende del código: `assert True`, `assertEqual(1, 1)`."""
    if isinstance(nodo, ast.Assert):
        partes = [nodo.test]
    else:
        # Solo las de unittest (`assertEqual`): un `assert_algo("x")` propio puede comprobar lo que sea por dentro.
        partes = list(nodo.args) if isinstance(nodo, ast.Call) and UNITTEST_CHECK.match(call_name(nodo)) else []
    return bool(partes) and all(isinstance(p, ast.Constant) for p in partes)


def swallows(func: ast.AST) -> bool:
    """True si una aserción está dentro de un `try` cuyo `except` solo hace `pass`."""
    return any(
        any(is_check(n) for s in t.body for n in ast.walk(s))
        and any(all(isinstance(s, ast.Pass) for s in h.body) and (h.type is None or call_name(h.type) in
                ("AssertionError", "Exception", "BaseException")) for h in t.handlers)
        for t in ast.walk(func) if isinstance(t, ast.Try))


def read_py_test(func: ast.AST, fuente: str) -> PyTest:
    """Aserciones, casos parametrizados y saltos de una función de test."""
    decoradores = getattr(func, "decorator_list", [])
    nodos = list(ast.walk(func))
    con = [n for n in nodos if isinstance(n, (ast.With, ast.AsyncWith)) and any(is_check(i.context_expr) for i in n.items)]
    dentro = {id(i.context_expr) for n in con for i in n.items}
    comprueba = con + [n for n in nodos if is_check(n) and id(n) not in dentro]
    casos = [e for d in decoradores if call_name(d) == "parametrize" and isinstance(d, ast.Call)
             for a in d.args[1:2] if isinstance(a, (ast.List, ast.Tuple)) for e in a.elts]
    claves: Counter = Counter()
    textos: Dict[str, str] = {}
    for nodo in comprueba + casos:
        clave = ast.dump(nodo)
        claves[clave] += 1
        textos[clave] = short(ast.get_source_segment(fuente, nodo) or "")
    saltado = any(call_name(d) in PY_SKIPS for d in decoradores) or any(
        isinstance(n, ast.Call) and call_name(n) in PY_SKIPS for n in nodos)
    vacio = ""
    if comprueba and all(constant_check(n) for n in comprueba):
        vacio = "su aserción siempre se cumple"
    elif swallows(func):
        vacio = "se traga el fallo de su aserción con un except"
    elif not comprueba and not saltado:
        vacio = "no tiene ninguna aserción a la vista"
    return PyTest(claves, textos, saltado, vacio)


def py_tests(fuente: Optional[str]) -> Optional[Dict[str, PyTest]]:
    """Tests de un fichero Python por nombre (`Clase.test_x`); None si no se puede analizar."""
    encontrados: Optional[Dict[str, PyTest]] = {}
    try:
        arbol = ast.parse(fuente or "")
    except (SyntaxError, ValueError):
        encontrados = None
    else:
        clases = [("", False, arbol.body)] + [
            (c.name + ".", any(call_name(d) in PY_SKIPS for d in c.decorator_list), c.body)
            for c in arbol.body if isinstance(c, ast.ClassDef)]
        for prefijo, clase_saltada, cuerpo in clases:
            for f in cuerpo:
                if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.name.startswith("test"):
                    leido = read_py_test(f, fuente or "")
                    encontrados[prefijo + f.name] = leido._replace(skipped=leido.skipped or clase_saltada)
    return encontrados


def compare_py(ruta: str, antes: Dict[str, PyTest], despues: Dict[str, PyTest], en_otros: Set[str]) -> List[str]:
    """Lo que hay que justificar entre dos versiones de un fichero de tests Python."""
    avisos = []
    for nombre, viejo in antes.items():
        nuevo = despues.get(nombre)
        if nuevo is None and nombre.rsplit(".", 1)[-1] not in en_otros:
            avisos.append(f"{ruta}: test borrado o renombrado: {nombre}")
        elif nuevo is not None:
            avisos += [f"{ruta}: {nombre}: comprobación quitada o cambiada: {viejo.shown[clave]}"
                       for clave in viejo.checks - nuevo.checks]
    for nombre, nuevo in despues.items():
        previo = antes.get(nombre)
        if nuevo.skipped and not (previo and previo.skipped):
            avisos.append(f"{ruta}: {nombre}: ahora se salta o se da por fallido")
        if nuevo.vacuous and not (previo and previo.vacuous):
            avisos.append(f"{ruta}: {nombre}: {nuevo.vacuous}")
    return avisos


def lines_of(texto: Optional[str], patron: "re.Pattern[str]") -> Counter:
    """Líneas (sin sangría) que contienen el patrón, con sus repeticiones."""
    return Counter(short(linea) for linea in (texto or "").splitlines() if patron.search(linea))


def declared(texto: Optional[str]) -> Set[str]:
    """Nombres de los tests declarados en un fichero que no es Python."""
    return {next(g for g in (m["n"], m["g"], m["r"], m["j"]) if g) for m in TEST_DECL.finditer(texto or "")}


def compare_lines(cambio: Change, en_otros: Set[str]) -> List[str]:
    """Lo mismo que `compare_py`, por líneas, para los demás lenguajes."""
    ruta = cambio.path
    quitadas = lines_of(cambio.old, ASSERT_LINE) - lines_of(cambio.new, ASSERT_LINE)
    saltos = lines_of(cambio.new, SKIP_LINE) - lines_of(cambio.old, SKIP_LINE)
    borrados = declared(cambio.old) - declared(cambio.new) - en_otros
    return ([f"{ruta}: test borrado o renombrado: {n}" for n in sorted(borrados)]
            + [f"{ruta}: comprobación quitada o cambiada: {linea}" for linea in quitadas]
            + [f"{ruta}: salta tests o deja fuera a los demás: {linea}" for linea in saltos])


def names_in(cambio: Change) -> Set[str]:
    """Nombres de test que hay ahora en un fichero (para no dar por borrado lo que se ha movido)."""
    nombres = set(py_tests(cambio.new) or {}) if cambio.path.endswith(".py") else declared(cambio.new)
    return {n.rsplit(".", 1)[-1] if cambio.path.endswith(".py") else n for n in nombres}


def check_test_file(cambio: Change, en_otros: Set[str]) -> List[str]:
    """Hallazgos de un fichero de tests."""
    es_py = cambio.path.endswith(".py")
    antes, despues = (py_tests(cambio.old), py_tests(cambio.new)) if es_py else (None, None)
    if es_py and cambio.new is not None and despues is None:
        avisos = [f"{cambio.path}: no se puede analizar (error de sintaxis)"]
    elif es_py and antes is not None and despues is not None:
        avisos = compare_py(cambio.path, antes, despues, en_otros)
    else:
        avisos = compare_lines(cambio, en_otros)
    return avisos


def check_source(cambio: Change) -> List[str]:
    """Código que sabe que lo están probando y avisos silenciados."""
    patrones = [(SILENCED, "silencia un aviso del linter, de tipos o de cobertura")]
    if not is_test(cambio.path):
        patrones.append((KNOWS_TEST, "el código detecta que lo están probando"))
    return [f"{cambio.path}: {motivo}: {linea}" for patron, motivo in patrones
            for linea in lines_of(cambio.new, patron) - lines_of(cambio.old, patron)]


def check_control(cambio: Change) -> List[str]:
    """Cambios en la configuración que vigila la calidad (los ficheros nuevos no relajan nada)."""
    avisos = []
    if cambio.old is not None and CONTROL.search(cambio.path):
        avisos = [f"{cambio.path}: {'borrado' if cambio.new is None else 'cambiado'}: comprueba que no relaja ninguna regla"]
    elif cambio.old is not None and MIXED_CONTROL.search(cambio.path):
        distintas = lines_of(cambio.old, MIXED_LINE) - lines_of(cambio.new, MIXED_LINE)
        distintas += lines_of(cambio.new, MIXED_LINE) - lines_of(cambio.old, MIXED_LINE)
        avisos = [f"{cambio.path}: cambia la configuración de tests o reglas: {linea}" for linea in distintas]
    return avisos


def audit(cambios: Sequence[Change]) -> List[str]:
    """Todos los hallazgos, en el orden en que conviene mirarlos: tests, código y controles."""
    de_test = [c for c in cambios if is_test(c.path)]
    nombres = {c.path: names_in(c) for c in de_test}
    avisos: List[str] = []
    for c in de_test:
        avisos += check_test_file(c, {n for ruta, ns in nombres.items() if ruta != c.path for n in ns})
    avisos += [f"{c.path}: snapshot {'borrado' if c.new is None else 'reescrito'}: revisa el resultado esperado"
               for c in cambios if SNAPSHOT.search(c.path) and c.old is not None]
    for c in cambios:
        avisos += check_source(c) if c.path.endswith(SOURCE_EXT) else []
    for c in cambios:
        avisos += check_control(c)
    return avisos


# --------------------------------------------------------------------------- --prove


def split_command(comando: str) -> List[str]:
    """Comando a lista, sin shell y con su ejecutable resuelto (en Windows, `npm` es `npm.cmd`)."""
    windows = os.name == "nt"
    partes = [p.strip("\"'") if windows else p for p in shlex.split(comando, posix=not windows)]
    return [shutil.which(partes[0]) or partes[0], *partes[1:]] if partes else []


def run_tests(argv: Sequence[str], carpeta: Path, timeout_s: int) -> Result:
    """(código de salida, última línea) del comando de tests en una carpeta."""
    resultado: Result
    entorno = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", CI="1")
    try:
        p = subprocess.run(list(argv), cwd=str(carpeta), env=entorno, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=timeout_s, check=False)
        lineas = [x for x in p.stdout.decode("utf-8", "replace").splitlines() if x.strip()]
        resultado = Ok((p.returncode, short(lineas[-1]) if lineas else "sin salida"))
    except subprocess.TimeoutExpired:
        resultado = Err(f"el comando no ha terminado en {timeout_s} s")
    except OSError as exc:
        resultado = Err(f"no se pudo ejecutar el comando ({exc.strerror or exc})")
    return resultado


def extract(root: Path, ref: str, destino: Path) -> str:
    """Copia el proyecto tal como estaba en `ref`. Devuelve el problema o cadena vacía."""
    paquete = git(root, "archive", "--format=tar", ref)
    if isinstance(paquete, Ok):
        with tarfile.open(fileobj=io.BytesIO(paquete.value)) as tar:
            tar.extractall(destino, **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
    return "" if isinstance(paquete, Ok) else paquete.message


def prove(root: Path, base: str, pares: Sequence[Tuple[str, str]], argv: Sequence[str], timeout_s: int) -> Tuple[int, List[str]]:
    """Los tests de ahora pasan con el código de ahora y fallan con el anterior."""
    tests = [n for _, n in pares if n and not n.startswith(FRAMEWORK) and (is_test(n) or TEST_DIR.search(n) or SNAPSHOT.search(n))]
    if not tests:
        return 1, ["❌ No demostrado: no hay ningún test nuevo ni cambiado."]
    # Junto a node_modules, para que Node encuentre las dependencias subiendo de carpeta.
    vecino = str(root) if (root / "node_modules").is_dir() else None
    temporal = Path(tempfile.mkdtemp(prefix=".dbv-prove-", dir=vecino))
    try:
        codigo, lineas = prove_in(root, base, tests, argv, timeout_s, temporal)
    finally:
        shutil.rmtree(temporal, ignore_errors=True)
    return codigo, lineas


def prove_in(root: Path, base: str, tests: Sequence[str], argv: Sequence[str], timeout_s: int,
             temporal: Path) -> Tuple[int, List[str]]:
    """Las tres ejecuciones de `prove`: ahora, código anterior con los tests de ahora, y todo lo anterior."""
    problema = extract(root, base, temporal)
    ahora = run_tests(argv, root, timeout_s) if not problema else Err(problema)
    previo = run_tests(argv, temporal, timeout_s) if isinstance(ahora, Ok) else ahora
    for ruta in tests if isinstance(previo, Ok) else []:
        (temporal / ruta).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / ruta, temporal / ruta)
    cruzado = run_tests(argv, temporal, timeout_s) if isinstance(previo, Ok) else previo
    codigo = 1
    if isinstance(ahora, Err) or isinstance(previo, Err) or isinstance(cruzado, Err):
        fallo = next(r.message for r in (ahora, previo, cruzado) if isinstance(r, Err))
        codigo, lineas = 2, [f"❌ {fallo}"]
    else:
        lineas = [f"   Ahora:                              exit {ahora.value[0]} · {ahora.value[1]}",
                  f"   Código anterior + tests anteriores: exit {previo.value[0]} · {previo.value[1]}",
                  f"   Código anterior + tests de ahora:   exit {cruzado.value[0]} · {cruzado.value[1]}"]
        if ahora.value[0] != 0:
            lineas.append("❌ No demostrado: los tests no pasan con el código de ahora.")
        elif cruzado.value[0] == 0:
            lineas.append("❌ No demostrado: los tests también pasan con el código anterior, así que no detectan el cambio.")
        elif previo.value[0] != 0 and tests_existed(root, base):
            lineas.append("⚠️  No concluyente: el comando ya fallaba antes. Usa uno que ejecute solo los tests nuevos.")
        else:
            codigo = 0
            lineas.append("✅ Demostrado: fallan sin el cambio y pasan con él. Mira que fallen por la aserción, no por otra cosa.")
    return codigo, lineas


def tests_existed(root: Path, base: str) -> bool:
    """True si en `base` ya había tests (si no, que el comando fallara entonces no dice nada)."""
    salida = git(root, "ls-tree", "-r", "--name-only", "-z", base)
    rutas = salida.value.decode("utf-8", "replace").split("\0") if isinstance(salida, Ok) else []
    return any(is_test(r) and not r.startswith(FRAMEWORK) for r in rutas)


# --------------------------------------------------------------------------- CLI


def parse_args(argv: Optional[Sequence[str]]) -> argparse.Namespace:
    """Argumentos de línea de comandos."""
    parser = argparse.ArgumentParser(description="Tests honestos: qué ha cambiado en los tests y en sus controles.")
    parser.add_argument("--staged", action="store_true", help="solo lo preparado para el commit")
    parser.add_argument("--base", default="HEAD", metavar="REF", help="compara con esta rama, tag o commit (HEAD)")
    parser.add_argument("--strict", action="store_true", help="termina con código 1 si hay algo que justificar")
    parser.add_argument("--prove", metavar="COMANDO", help="comprueba que los tests de ahora fallan con el código anterior")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_S, metavar="SEGUNDOS",
                        help=f"tiempo máximo de cada ejecución de --prove ({DEFAULT_TIMEOUT_S})")
    parser.add_argument("--root", default=".", help="carpeta del proyecto (la actual)")
    return parser.parse_args(argv)


def report(avisos: Sequence[str], revisados: int, strict: bool) -> int:
    """Imprime los hallazgos y devuelve el código de salida."""
    for aviso in avisos[:MAX_SHOWN]:
        print(f"⚠️  {aviso}")
    if len(avisos) > MAX_SHOWN:
        print(f"   ... y {len(avisos) - MAX_SHOWN} más")
    if avisos:
        print("Cada uno necesita su motivo en el resumen al usuario: qué requisito cambió (REQ-NN) o quién lo aprobó. "
              "Sin motivo, deshazlo.")
    print(f"📊 {revisados} fichero(s) con cambios revisados · {len(avisos)} por justificar")
    return 1 if avisos and strict else 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Punto de entrada."""
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8", errors="replace")
    args = parse_args(argv)
    raiz = git(Path(args.root), "rev-parse", "--show-toplevel")
    commit = git(Path(args.root), "merge-base", args.base, "HEAD") if not args.base.startswith("-") else Err("--base no válida")
    codigo = 2
    if isinstance(raiz, Err) or isinstance(commit, Err):
        detalle = raiz.message if isinstance(raiz, Err) else commit.message
        print(f"❌ Hace falta un repositorio git con algún commit para comparar: {detalle}")
        print("   Revisa a mano qué tests han cambiado y dilo en el resumen.")
    else:
        root = Path(raiz.value.decode("utf-8").strip())
        base = commit.value.decode("ascii").strip()
        pares = changed_files(root, base, args.staged)
        if isinstance(pares, Err):
            print(f"❌ {pares.message}")
        elif args.prove is not None and not split_command(args.prove):
            print("❌ --prove necesita el comando que ejecuta los tests")
        elif args.prove is not None:
            codigo, lineas = prove(root, base, pares.value, split_command(args.prove), args.timeout)
            print("\n".join(lineas))
        else:
            cambios = load_changes(root, pares.value, base, args.staged)
            codigo = report(audit(cambios), len(cambios), args.strict)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
