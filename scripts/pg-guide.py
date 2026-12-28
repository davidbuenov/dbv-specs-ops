#!/usr/bin/env python3
# =============================================================================
# dbv-specs-ops — Procedural Graph guide: validator, 2-hop context and command sync (v3.1.0)
# Copyright (c) 2026 David Bueno Vallejo
# Licensed under the MIT License. See LICENSE for details.
# Built with dbv-specs-ops · https://github.com/davidbuenov/dbv-specs-ops
# =============================================================================
"""Grafo de fases de dbv-specs-ops (`docs/PROCEDURAL_GRAPH.json`). Solo librería estándar (Python 3.8+).

Inspirado en *Procedural Graphs* (Lu et al., arXiv:2609.09153): el ciclo SDD se describe como
transiciones (origen, relación, destino) con `condition`, `guidance` y `pitfalls`, y a cada fase solo
se le entrega su vecindario cercano en lugar de todas las reglas de todas las fases.

Qué hace:
  --validate         Comprueba la estructura: IDs, relaciones, atributos y que todo nodo sea alcanzable
                     desde el nodo inicial y llegue al nodo final (sin callejones sin salida).
  --node FASE        Imprime el contexto de una fase (`Build`, `build` o `/dbv-build`): las transiciones de
                     entrada (cómo ejecutarla), las salidas y el horizonte a 2 saltos.
  --write            Regenera todo lo derivado: el bloque del grafo de `docs/phases/*.md` (entre
                     marcadores) y los atajos de `.claude/commands/` y `.agents/skills/`.
  --check            Falla si algo de lo anterior no coincide con el grafo (lo usa `dbv-lint.py`).
  --write-commands, --check-commands, --write-skills, --check-skills
                     Lo mismo, solo para una carpeta de atajos (con `--commands-dir` / `--skills-dir`).
  --bundle FICHERO   Une MASTER_PROMPT.md y todos los ficheros de fase en uno, para chats web sin acceso
                     a ficheros.

Las instrucciones de cada fase viven en `docs/phases/<fase>.md`. Los comandos y las skills son atajos sin
reglas propias: escribir «fase build», `/dbv-build` o `$dbv-build` lleva a leer los mismos ficheros.

Códigos de salida: 0 = correcto; 1 = grafo inválido o comandos desincronizados; 2 = uso/entorno.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import deque
from pathlib import Path
from typing import Any, Dict, List, NamedTuple, Optional, Sequence, Set, Union

FRAMEWORK_DIR = Path(__file__).resolve().parent.parent
GRAPH_PATH = FRAMEWORK_DIR / "docs" / "PROCEDURAL_GRAPH.json"
COMMANDS_DIR = FRAMEWORK_DIR / ".claude" / "commands"
SKILLS_DIR = FRAMEWORK_DIR / ".agents" / "skills"
PHASES_DIR = FRAMEWORK_DIR / "docs" / "phases"
SKILL_PREFIX = "dbv-"
EDGE_ATTRIBUTES = ("condition", "guidance", "pitfalls")
BEGIN_MARKER = "<!-- pg-guide:begin"
END_MARKER = "<!-- pg-guide:end -->"
GENERATED_NOTE = (
    " · generado desde docs/PROCEDURAL_GRAPH.json — no lo edites a mano: "
    "python dbv-specs-ops/scripts/pg-guide.py --write -->"
)
BEGIN_LINE = BEGIN_MARKER + GENERATED_NOTE
COMMAND_LINE = "<!-- pg-guide:command" + GENERATED_NOTE
SKILL_LINE = "<!-- pg-guide:skill" + GENERATED_NOTE
MISSING_REASON = "falta el fichero o no se puede leer"
LEGACY_RE = re.compile(r"(?m)^description:.*\(dbv-specs-ops\)")
ARGUMENTS_LINE = "$ARGUMENTS"
PHASE_FOOTER = (
    "*Rutas relativas a `dbv-specs-ops/`. Lee la `🚫 Rejection Memory` de `memory.md` antes de proponer "
    "un enfoque: lo que ya se descartó no se vuelve a proponer sin explicar qué ha cambiado.*\n"
)


class Ok(NamedTuple):
    value: Any


class Err(NamedTuple):
    message: str


Result = Union[Ok, Err]


class Edge(NamedTuple):
    source: str
    relation: str
    target: str
    condition: str
    guidance: str
    pitfalls: str


class Graph(NamedTuple):
    nodes: Dict[str, Dict[str, Any]]
    edges: List[Edge]
    start: str
    end: str


class Drift(NamedTuple):
    path: Path
    reason: str  # MISSING_REASON | "... no coincide con PROCEDURAL_GRAPH.json"


# --------------------------------------------------------------------------- utilidades


def configure_output() -> None:
    """Evita `UnicodeEncodeError` en consolas/redirecciones de Windows (cp1252)."""
    for flujo in (sys.stdout, sys.stderr):
        reconfigure = getattr(flujo, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8", errors="replace")


def read_text(path: Path) -> Result:
    """Lee un fichero UTF-8 como texto."""
    try:
        resultado: Result = Ok(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        resultado = Err(f"{path.as_posix()}: no se pudo leer ({exc})")
    return resultado


def load_graph(path: Path) -> Result:
    """Carga el JSON del grafo. Un fichero ausente o mal formado es un `Err`, no una excepción."""
    leido = read_text(path)
    if isinstance(leido, Err):
        return leido
    try:
        resultado: Result = Ok(json.loads(leido.value))
    except ValueError as exc:
        resultado = Err(f"{path.as_posix()}: JSON inválido ({exc})")
    return resultado


def text_field(item: Dict[str, Any], key: str) -> str:
    """Valor de texto de un campo, o cadena vacía si falta o no es texto."""
    valor = item.get(key)
    return valor.strip() if isinstance(valor, str) else ""


# --------------------------------------------------------------------------- validación


def node_issues(data: Dict[str, Any]) -> List[str]:
    """Nodos: lista de objetos con `id` único, `type` permitido, descripción y comando único."""
    problemas: List[str] = []
    nodos = data.get("nodes")
    tipos = data.get("node_types")
    if not isinstance(nodos, list) or not nodos:
        return ["'nodes' debe ser una lista no vacía."]
    tipos_validos = set(tipos) if isinstance(tipos, list) else set()
    vistos: Set[str] = set()
    comandos: Set[str] = set()
    for posicion, nodo in enumerate(nodos):
        if not isinstance(nodo, dict):
            problemas.append(f"Nodo #{posicion}: debe ser un objeto.")
            continue
        ident = text_field(nodo, "id")
        comando = text_field(nodo, "command")
        if not ident:
            problemas.append(f"Nodo #{posicion}: falta 'id'.")
        elif ident in vistos:
            problemas.append(f"Nodo '{ident}': ID duplicado.")
        vistos.add(ident)
        if nodo.get("type") not in tipos_validos:
            problemas.append(f"Nodo '{ident}': tipo '{nodo.get('type')}' fuera de 'node_types'.")
        if not text_field(nodo, "description"):
            problemas.append(f"Nodo '{ident}': falta 'description'.")
        if comando and (not comando.startswith("/") or comando in comandos):
            problemas.append(f"Nodo '{ident}': comando '{comando}' inválido o repetido.")
        comandos.add(comando)
    return problemas


def edge_issues(data: Dict[str, Any], node_ids: Set[str]) -> List[str]:
    """Aristas: extremos existentes, relación del vocabulario, los tres atributos y sin duplicados."""
    problemas: List[str] = []
    aristas = data.get("edges")
    relaciones = data.get("relations")
    if not isinstance(aristas, list) or not aristas:
        return ["'edges' debe ser una lista no vacía."]
    relaciones_validas = set(relaciones) if isinstance(relaciones, list) else set()
    vistas: Set[str] = set()
    for posicion, arista in enumerate(aristas):
        if not isinstance(arista, dict):
            problemas.append(f"Arista #{posicion}: debe ser un objeto.")
            continue
        origen = text_field(arista, "source")
        destino = text_field(arista, "target")
        relacion = text_field(arista, "relation")
        etiqueta = f"Arista #{posicion} ({origen} -{relacion}-> {destino})"
        if origen not in node_ids or destino not in node_ids:
            problemas.append(f"{etiqueta}: apunta a un nodo inexistente.")
        if origen == destino:
            problemas.append(f"{etiqueta}: un nodo no puede transitar a sí mismo.")
        if relacion not in relaciones_validas:
            problemas.append(f"{etiqueta}: relación fuera de 'relations'.")
        faltan = [clave for clave in EDGE_ATTRIBUTES if not text_field(arista, clave)]
        if faltan:
            problemas.append(f"{etiqueta}: faltan atributos: {', '.join(faltan)}.")
        clave_unica = f"{origen}|{relacion}|{destino}"
        if clave_unica in vistas:
            problemas.append(f"{etiqueta}: transición duplicada.")
        vistas.add(clave_unica)
    return problemas


def reachable(start: str, adjacency: Dict[str, List[str]]) -> Set[str]:
    """Nodos alcanzables desde `start` siguiendo la adyacencia dada (BFS)."""
    alcanzados = {start}
    pendientes = deque([start])
    while pendientes:
        actual = pendientes.popleft()
        for vecino in adjacency.get(actual, []):
            if vecino not in alcanzados:
                alcanzados.add(vecino)
                pendientes.append(vecino)
    return alcanzados


def reachability_issues(data: Dict[str, Any], node_ids: Set[str]) -> List[str]:
    """Inicio sin entradas, final sin salidas, todo alcanzable desde el inicio y todo llega al final.

    Equivale a la comprobación estructural previa (`PrepareCandidate`) del Algoritmo 1 del paper,
    endurecida: además de exigir camino hacia un terminal, exige que el terminal sea `end_node` y que
    ningún nodo quede huérfano respecto a `start_node`.
    """
    inicio = text_field(data, "start_node")
    final = text_field(data, "end_node")
    if inicio not in node_ids or final not in node_ids:
        return ["'start_node' y 'end_node' deben ser IDs de nodos existentes."]
    problemas: List[str] = []
    salida: Dict[str, List[str]] = {ident: [] for ident in node_ids}
    entrada: Dict[str, List[str]] = {ident: [] for ident in node_ids}
    for arista in data.get("edges", []):
        origen = text_field(arista, "source") if isinstance(arista, dict) else ""
        destino = text_field(arista, "target") if isinstance(arista, dict) else ""
        if origen in node_ids and destino in node_ids:
            salida[origen].append(destino)
            entrada[destino].append(origen)
    if entrada[inicio]:
        problemas.append(f"El nodo inicial '{inicio}' no puede tener transiciones de entrada.")
    if salida[final]:
        problemas.append(f"El nodo final '{final}' no puede tener transiciones de salida.")
    huerfanos = sorted(node_ids - reachable(inicio, salida))
    sin_salida = sorted(node_ids - reachable(final, entrada))
    if huerfanos:
        problemas.append(f"Nodos inalcanzables desde '{inicio}': {', '.join(huerfanos)}.")
    if sin_salida:
        problemas.append(f"Nodos sin camino hasta '{final}' (callejón sin salida): {', '.join(sin_salida)}.")
    return problemas


def validate_graph(data: Any) -> List[str]:
    """Todas las comprobaciones estructurales. Lista vacía = grafo válido."""
    if not isinstance(data, dict):
        return ["La raíz del grafo debe ser un objeto JSON."]
    problemas = node_issues(data)
    ids = {text_field(n, "id") for n in data.get("nodes", []) if isinstance(n, dict)} - {""}
    problemas.extend(edge_issues(data, ids))
    if not problemas:
        problemas.extend(reachability_issues(data, ids))
    return problemas


def build_graph(data: Dict[str, Any]) -> Graph:
    """Convierte un grafo ya validado en estructuras tipadas (conserva el orden del JSON)."""
    nodos = {text_field(n, "id"): n for n in data["nodes"]}
    aristas = [
        Edge(*(text_field(a, clave) for clave in ("source", "relation", "target", *EDGE_ATTRIBUTES)))
        for a in data["edges"]
    ]
    return Graph(nodos, aristas, text_field(data, "start_node"), text_field(data, "end_node"))


# --------------------------------------------------------------------------- contexto de una fase


def resolve_node(graph: Graph, query: str) -> Optional[str]:
    """Localiza la fase por ID, nombre o atajo, sin distinguir mayúsculas (`Build`, `fase build`, `/dbv-build`)."""
    buscado = query.strip().lower().lstrip("/$")
    buscado = buscado[len("fase "):].strip() if buscado.startswith("fase ") else buscado
    encontrado: Optional[str] = None
    for ident, nodo in graph.nodes.items():
        if buscado and buscado in (ident.lower(), phase_slug(nodo), skill_name(nodo)):
            encontrado = ident
            break
    return encontrado


def edge_lines(edge: Edge, label: str, full: bool) -> List[str]:
    """Una transición en Markdown; `full=False` solo muestra la condición (vuelta a una fase ya vista)."""
    lineas = [f"- {label} — *si:* {edge.condition}"]
    if full:
        lineas.append(f"  - *Cómo:* {edge.guidance}")
        lineas.append(f"  - *Evita:* {edge.pitfalls}")
    return lineas


def render_context(graph: Graph, node_id: str, hops: int = 2, brief: bool = False) -> str:
    """Contexto local de una fase: entradas (cómo ejecutarla), salidas (salto 1) y horizonte (salto 2…).

    En el paper el agente se localiza en su último paso completado y lee las transiciones salientes; aquí
    la fase se conoce por el comando, así que las transiciones de entrada aportan el «cómo» de la fase y
    las de salida, las puertas que tendrá que cumplir y lo que revisará su trabajo. Con `brief`, las
    salidas y el horizonte solo muestran su condición: el «cómo» está en el fichero de esa otra fase.
    """
    lineas = [
        f"## 🕸️ Grafo de fases — nodo activo: {node_id}",
        "",
        text_field(graph.nodes[node_id], "description"),
        "",
    ]
    entradas = [e for e in graph.edges if e.target == node_id]
    if entradas:
        lineas.append("**Al entrar** — la transición por la que llegas fija la condición, cómo ejecutar esta fase y qué evitar:")
        for arista in entradas:
            lineas.extend(edge_lines(arista, f"desde {arista.source} ({arista.relation})", True))
        lineas.append("")
    vistos: Set[str] = {node_id}
    frontera: List[str] = [node_id]
    for salto in range(1, hops + 1):
        aristas = [e for e in graph.edges if e.source in frontera]
        if not aristas:
            break
        lineas.append(
            "**Salidas** (salto 1) — a dónde puedes ir y con qué condición:" if salto == 1
            else f"**Horizonte** (salto {salto}) — lo que vendrá después y revisará tu trabajo:"
        )
        siguiente: List[str] = []
        for arista in aristas:
            nueva = arista.target not in vistos
            flecha = "→" if nueva else "↩"
            lineas.extend(edge_lines(arista, f"{arista.source} {flecha} {arista.target} ({arista.relation})", nueva and not brief))
            if nueva and arista.target not in siguiente:
                siguiente.append(arista.target)
        vistos.update(siguiente)
        frontera = siguiente
        lineas.append("")
    return "\n".join(lineas).rstrip() + "\n"


# --------------------------------------------------------------------------- ficheros de fase y sus atajos


def phase_slug(node: Dict[str, Any]) -> str:
    """Nombre corto de la fase (`spec`, `code-simplify`...). Vacío si la fase no tiene comando."""
    nombre = text_field(node, "command").lstrip("/")
    return nombre[len(SKILL_PREFIX):] if nombre.startswith(SKILL_PREFIX) else nombre


def phase_files(node: Dict[str, Any]) -> List[str]:
    """Ficheros que hay que leer al entrar en la fase, relativos a la carpeta del framework."""
    ficheros = node.get("files")
    return [f for f in ficheros if isinstance(f, str)] if isinstance(ficheros, list) else []


def write_text(path: Path, text: str) -> None:
    """Escribe `text` con fin de línea LF también en Windows (3.8+), creando las carpetas que falten."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fichero:
        fichero.write(text)


def phase_block(graph: Graph, node_id: str) -> str:
    """Bloque del grafo al final del fichero de fase: cuándo se entra y se sale, sin repetir otras fases."""
    return f"{BEGIN_LINE}\n{render_context(graph, node_id, brief=True)}\n{PHASE_FOOTER}{END_MARKER}"


def splice_block(text: str, block: str) -> str:
    """Sustituye el bloque entre marcadores; si no existe, lo añade al final."""
    inicio = text.find(BEGIN_MARKER)
    fin = text.find(END_MARKER, inicio + 1) if inicio >= 0 else -1
    if inicio >= 0 and fin > inicio:
        resultado = text[:inicio] + block + text[fin + len(END_MARKER):]
    else:
        resultado = text.rstrip("\n") + "\n\n" + block + "\n"
    return resultado


def sync_phases(graph: Graph, phases_dir: Path, write: bool) -> List[Drift]:
    """Compara (o reescribe, con `write`) el bloque del grafo de cada `docs/phases/<fase>.md`.

    Lo que hay fuera de los marcadores es la fuente de las instrucciones de la fase y no se toca.
    """
    desajustes: List[Drift] = []
    for ident, nodo in graph.nodes.items():
        nombre = phase_slug(nodo)
        if not nombre:
            continue
        ruta = phases_dir / f"{nombre}.md"
        leido = read_text(ruta)
        if isinstance(leido, Err):
            desajustes.append(Drift(ruta, MISSING_REASON))
            continue
        esperado = splice_block(leido.value, phase_block(graph, ident))
        if esperado != leido.value and write:
            write_text(ruta, esperado)
            print(f"✏️  {ruta.name}: bloque del grafo regenerado.")
        elif esperado != leido.value:
            desajustes.append(Drift(ruta, "el bloque del grafo no coincide con PROCEDURAL_GRAPH.json"))
    return desajustes


def shortcut_body(node: Dict[str, Any]) -> str:
    """Texto común de los atajos: lo mismo que escribir «fase <nombre>», sin reglas propias."""
    ficheros = "\n".join(f"   - `dbv-specs-ops/{fichero}`" for fichero in phase_files(node))
    return (
        f"Esto equivale a escribir «fase {phase_slug(node)}»: ejecuta ahora esa fase completa.\n\n"
        "1. Si aún no has leído `dbv-specs-ops/docs/MASTER_PROMPT.md` en esta sesión, léelo entero.\n"
        "2. Lee enteros estos ficheros y síguelos; aquí no hay instrucciones propias, así que no trabajes de memoria:\n"
        f"{ficheros}\n\n"
        "En el repositorio del propio framework, las rutas van sin `dbv-specs-ops/`.\n"
    )


def command_text(graph: Graph, node_id: str) -> str:
    """Contenido completo del comando de Claude Code de una fase."""
    nodo = graph.nodes[node_id]
    descripcion = f"Fase {phase_slug(nodo)} de dbv-specs-ops. {text_field(nodo, 'description')}"
    return (
        f"---\ndescription: {json.dumps(descripcion, ensure_ascii=False)}\n---\n"
        f"{COMMAND_LINE}\n{shortcut_body(nodo)}\n{ARGUMENTS_LINE}\n"
    )


def skill_name(node: Dict[str, Any]) -> str:
    """Nombre de la skill de una fase (`dbv-spec`, `dbv-code-simplify`...). Vacío si la fase no tiene comando."""
    nombre = phase_slug(node)
    return f"{SKILL_PREFIX}{nombre}" if nombre else ""


def skill_text(graph: Graph, node_id: str) -> str:
    """Contenido completo de la skill de una fase: el mismo atajo, en formato Agent Skills.

    El `description` es lo único que el asistente ve en cada turno (carga progresiva), así que dice qué
    hace la fase, cuándo usarla y cuándo no. Va como cadena JSON, que es YAML válido y evita problemas
    con los dos puntos o las comillas del texto del grafo.
    """
    nodo = graph.nodes[node_id]
    nombre = phase_slug(nodo)
    descripcion = (
        f"Ejecuta la fase {nombre} del ciclo Spec-Driven Development de dbv-specs-ops. "
        f"{text_field(nodo, 'description')} Úsala al entrar en esa fase o cuando el usuario escriba «fase {nombre}». "
        "No la uses para otra fase ni para cambios fuera del ciclo."
    )
    return (
        "---\n"
        f"name: {skill_name(nodo)}\n"
        f"description: {json.dumps(descripcion, ensure_ascii=False)}\n"
        "---\n"
        f"{SKILL_LINE}\n{shortcut_body(nodo)}"
    )


def sync_files(expected: Dict[Path, str], write: bool, missing_ok: bool) -> List[Drift]:
    """Compara (o escribe, con `write`) ficheros generados enteros. Devuelve los desajustes.

    `missing_ok` ignora los ausentes: en la raíz de un proyecto el usuario puede no haberlos copiado todos.
    """
    desajustes: List[Drift] = []
    for ruta, esperado in expected.items():
        leido = read_text(ruta)
        actual = leido.value if isinstance(leido, Ok) else None
        if actual == esperado or (missing_ok and not ruta.is_file()):
            continue
        if write:
            write_text(ruta, esperado)
            print(f"✏️  {ruta.parent.name}/{ruta.name}: generado desde el grafo.")
        else:
            desajustes.append(Drift(ruta, MISSING_REASON if actual is None else "no coincide con PROCEDURAL_GRAPH.json"))
    return desajustes


def sync_commands(graph: Graph, commands_dir: Path, write: bool, missing_ok: bool = False) -> List[Drift]:
    """Comandos de Claude Code (`.claude/commands/dbv-<fase>.md`)."""
    esperados = {commands_dir / f"{skill_name(n)}.md": command_text(graph, i) for i, n in graph.nodes.items() if skill_name(n)}
    return sync_files(esperados, write, missing_ok)


def sync_skills(graph: Graph, skills_dir: Path, write: bool, missing_ok: bool = False) -> List[Drift]:
    """Skills por fase (`.agents/skills/dbv-<fase>/SKILL.md`)."""
    esperados = {skills_dir / skill_name(n) / "SKILL.md": skill_text(graph, i) for i, n in graph.nodes.items() if skill_name(n)}
    return sync_files(esperados, write, missing_ok)


def legacy_commands(graph: Graph, commands_dir: Path) -> List[Path]:
    """Comandos sin prefijo que dejó una versión anterior a la 3.5.0 (`/plan`, `/ship`...).

    Chocan con los comandos nativos de los asistentes. Solo cuenta el fichero que se identifica como del
    framework en su `description`: un `plan.md` propio del usuario no se señala.
    """
    encontrados: List[Path] = []
    for nodo in graph.nodes.values():
        ruta = commands_dir / f"{phase_slug(nodo)}.md"
        leido = read_text(ruta) if phase_slug(nodo) and ruta.is_file() else Err("")
        if isinstance(leido, Ok) and LEGACY_RE.search(leido.value):
            encontrados.append(ruta)
    return encontrados


def bundle_text(graph: Graph, framework_dir: Path) -> Result:
    """Todo el prompt en un solo texto, para chats web donde la IA no puede abrir ficheros."""
    rutas = ["docs/MASTER_PROMPT.md", "docs/BOOTSTRAP.md"]
    for nodo in graph.nodes.values():
        rutas.extend(f for f in phase_files(nodo) if f not in rutas)
    leidos = {ruta: read_text(framework_dir / ruta) for ruta in rutas}
    fallos = [leido.message for leido in leidos.values() if isinstance(leido, Err)]
    partes = ["<!-- Generado con pg-guide.py --bundle. Los ficheros que cita MASTER_PROMPT.md van incluidos debajo. -->\n"]
    partes.extend(f"<!-- fichero: dbv-specs-ops/{ruta} -->\n{leido.value.strip()}\n"
                  for ruta, leido in leidos.items() if isinstance(leido, Ok))
    resultado: Result = Err("; ".join(fallos)) if fallos else Ok("\n".join(partes))
    return resultado


# --------------------------------------------------------------------------- CLI


def parse_args(argv: Optional[Sequence[str]]) -> argparse.Namespace:
    """Argumentos de línea de comandos."""
    parser = argparse.ArgumentParser(
        prog="pg-guide.py",
        description="Grafo de fases de dbv-specs-ops: validación, contexto a 2 saltos y sincronía de fases y atajos.",
    )
    accion = parser.add_mutually_exclusive_group()
    accion.add_argument("--validate", action="store_true", help="Solo valida el grafo (acción por defecto).")
    accion.add_argument("--node", help="Fase a mostrar (Build, build o /dbv-build).")
    accion.add_argument("--write", action="store_true", help="Regenera docs/phases/, los comandos y las skills.")
    accion.add_argument("--check", action="store_true", help="Falla si docs/phases/, los comandos o las skills no coinciden.")
    accion.add_argument("--bundle", metavar="FICHERO", help="Une el prompt y las fases en un fichero para chats web.")
    accion.add_argument("--write-commands", action="store_true", help="Genera un comando por fase en .claude/commands/.")
    accion.add_argument("--check-commands", action="store_true", help="Falla si algún comando no coincide con el grafo.")
    accion.add_argument("--write-skills", action="store_true", help="Genera una skill por fase en .agents/skills/.")
    accion.add_argument("--check-skills", action="store_true", help="Falla si alguna skill no coincide con el grafo.")
    parser.add_argument("--hops", type=int, default=2, help="Saltos de salida a mostrar con --node (por defecto 2).")
    parser.add_argument("--graph", default=str(GRAPH_PATH), help="Ruta del grafo (por defecto docs/PROCEDURAL_GRAPH.json).")
    parser.add_argument("--commands-dir", default=str(COMMANDS_DIR), help="Carpeta de comandos (por defecto .claude/commands del framework).")
    parser.add_argument("--skills-dir", default=str(SKILLS_DIR), help="Carpeta de skills (por defecto .agents/skills del framework).")
    return parser.parse_args(argv)


def sync_targets(args: argparse.Namespace) -> List[str]:
    """Qué se sincroniza según la acción pedida (lista vacía si la acción es otra)."""
    todo = args.write or args.check
    elegidos = (("fases", todo), ("comandos", todo or args.write_commands or args.check_commands),
                ("skills", todo or args.write_skills or args.check_skills))
    return [nombre for nombre, activo in elegidos if activo]


def run_sync(args: argparse.Namespace, graph: Graph) -> List[Drift]:
    """Escribe o comprueba lo que indique `sync_targets` y devuelve los desajustes."""
    escribir = args.write or args.write_commands or args.write_skills
    objetivos = sync_targets(args)
    comandos = Path(args.commands_dir)
    desajustes: List[Drift] = []
    if "fases" in objetivos:
        desajustes.extend(sync_phases(graph, PHASES_DIR, escribir))
    if "comandos" in objetivos:
        # Fuera del framework (copia en la raíz del proyecto) el usuario puede no haber copiado todos.
        ajena = comandos.resolve() != COMMANDS_DIR.resolve()
        desajustes.extend(sync_commands(graph, comandos, escribir, missing_ok=ajena))
    if "skills" in objetivos:
        desajustes.extend(sync_skills(graph, Path(args.skills_dir), escribir))
    return desajustes


def run_action(args: argparse.Namespace, graph: Graph) -> int:
    """Ejecuta la acción pedida sobre un grafo válido y devuelve el código de salida."""
    codigo = 0
    if args.node:
        ident = resolve_node(graph, args.node)
        if ident is None:
            print(f"❌ Fase '{args.node}' no encontrada. Fases: {', '.join(graph.nodes)}.", file=sys.stderr)
            codigo = 2
        else:
            print(render_context(graph, ident, args.hops), end="")
    elif args.bundle:
        paquete = bundle_text(graph, FRAMEWORK_DIR)
        if isinstance(paquete, Err):
            print(f"❌ {paquete.message}", file=sys.stderr)
            codigo = 2
        else:
            write_text(Path(args.bundle), paquete.value)
            print(f"✅ {args.bundle}: {len(paquete.value.encode('utf-8')) // 1024} KB.")
    elif sync_targets(args):
        desajustes = run_sync(args, graph)
        for desajuste in desajustes:
            print(f"❌ {desajuste.path.as_posix()}: {desajuste.reason}.")
        codigo = 1 if desajustes else 0
        if not desajustes:
            print(f"✅ Sincronizado con PROCEDURAL_GRAPH.json: {', '.join(sync_targets(args))}.")
    else:
        print(f"✅ PROCEDURAL_GRAPH.json válido: {len(graph.nodes)} nodos, {len(graph.edges)} transiciones.")
    return codigo


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Punto de entrada."""
    configure_output()
    args = parse_args(argv)
    if args.hops < 1:
        print("❌ --hops debe ser 1 o mayor.", file=sys.stderr)
        return 2
    cargado = load_graph(Path(args.graph))
    if isinstance(cargado, Err):
        print(f"❌ {cargado.message}", file=sys.stderr)
        return 2
    problemas = validate_graph(cargado.value)
    if problemas:
        print(f"❌ {Path(args.graph).name} no es válido:")
        print("\n".join(f"  - {problema}" for problema in problemas))
        return 1
    return run_action(args, build_graph(cargado.value))


if __name__ == "__main__":
    sys.exit(main())
