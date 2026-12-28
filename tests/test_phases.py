# =============================================================================
# dbv-specs-ops — Tests de los ficheros de fase y sus atajos
# Copyright (c) 2026 David Bueno Vallejo
# Licensed under the MIT License. See LICENSE for details.
# Built with dbv-specs-ops · https://github.com/davidbuenov/dbv-specs-ops
# =============================================================================
"""«fase build», `/dbv-build` y `$dbv-build` llevan a los mismos ficheros, y no falta ninguno."""

import importlib.util
import re
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    """Importa un script cuyo nombre lleva guion."""
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), ROOT / "scripts" / f"{name}.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


pg = load("pg-guide")
audit = load("agent-audit")
GRAPH = pg.build_graph(pg.load_graph(ROOT / "docs" / "PROCEDURAL_GRAPH.json").value)
PHASES = {pg.phase_slug(n): n for n in GRAPH.nodes.values() if pg.phase_slug(n)}


class PhaseFiles(unittest.TestCase):
    def test_every_path_reads_the_same_files(self):
        """La fila de la tabla de MASTER_PROMPT.md, el comando y la skill citan los mismos ficheros."""
        master = (ROOT / "docs" / "MASTER_PROMPT.md").read_text(encoding="utf-8")
        self.assertEqual(len(PHASES), 7)
        for nombre, nodo in PHASES.items():
            esperados = pg.phase_files(nodo)
            fila = next(l for l in master.splitlines() if l.startswith("|") and f"«fase {nombre}»" in l)
            comando = (ROOT / ".claude" / "commands" / f"dbv-{nombre}.md").read_text(encoding="utf-8")
            skill = (ROOT / ".agents" / "skills" / f"dbv-{nombre}" / "SKILL.md").read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"`(docs/[^`]+)`", fila), esperados)
            for texto in (comando, skill):
                citados = re.findall(r"   - `dbv-specs-ops/([^`]+)`", texto)
                self.assertEqual(citados, esperados)
            self.assertTrue(all((ROOT / f).is_file() for f in esperados))

    def test_generated_files_in_sync(self):
        self.assertEqual(pg.sync_phases(GRAPH, pg.PHASES_DIR, write=False), [])
        self.assertEqual(pg.sync_commands(GRAPH, pg.COMMANDS_DIR, write=False), [])
        self.assertEqual(pg.sync_skills(GRAPH, pg.SKILLS_DIR, write=False), [])

    def test_resolve_accepts_every_form(self):
        for forma in ("Simplify", "fase code-simplify", "/dbv-code-simplify", "$dbv-code-simplify", "/code-simplify"):
            self.assertEqual(pg.resolve_node(GRAPH, forma), "Simplify", forma)
        self.assertIsNone(pg.resolve_node(GRAPH, "deploy"))

    def test_bundle_contains_every_phase(self):
        paquete = pg.bundle_text(GRAPH, ROOT).value
        for nombre in PHASES:
            self.assertIn(f"<!-- fichero: dbv-specs-ops/docs/phases/{nombre}.md -->", paquete)

    def test_legacy_commands_ignores_user_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            (carpeta / "plan.md").write_text("---\ndescription: Mi plan de viajes\n---\n", encoding="utf-8")
            (carpeta / "ship.md").write_text(
                "---\ndescription: Fase Ship del ciclo SDD (dbv-specs-ops) — versionado\n---\n", encoding="utf-8")
            self.assertEqual([p.name for p in pg.legacy_commands(GRAPH, carpeta)], ["ship.md"])


class PromptAudit(unittest.TestCase):
    def test_missing_phase_file_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            shutil.copytree(ROOT / "docs", raiz / "dbv-specs-ops" / "docs")
            self.assertEqual(audit.check_prompt_files(raiz), [])
            (raiz / "dbv-specs-ops" / "docs" / "phases" / "build.md").unlink()
            hallazgos = audit.check_prompt_files(raiz)
            self.assertEqual([h.level for h in hallazgos], ["error"])
            self.assertIn("docs/phases/build.md", hallazgos[0].message)


if __name__ == "__main__":
    unittest.main()
