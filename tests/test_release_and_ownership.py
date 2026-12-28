"""Incidentes reales: Release que se queda en borrador y CHANGELOG mezclado con el del framework.

Sin red: `gh` y `git` se sustituyen por respuestas simuladas. Ejecutar: python -m unittest discover -s tests
"""
import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def load(name):
    """Importa un script cuyo nombre lleva guion."""
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


release = load("release-notes")
audit = load("doc-audit")


class FakeGitHub:
    """Un repositorio con un Release y sus workflows; recuerda si se ha publicado."""

    def __init__(self, draft=True, conclusion="success", status="completed", assets=("app.msi",), tags=("v1.0.0", "v1.1.0")):
        self.draft, self.conclusion, self.status, self.assets, self.tags = draft, conclusion, status, assets, tags
        self.edits, self.creates, self.notes = [], [], None

    def run(self, args, input_bytes=None):
        """Sustituye a `release-notes.run`."""
        line, out = " ".join(args), ""
        if line.startswith("git ls-remote"):
            out = "\n".join(f"abc\trefs/tags/{t}" for t in self.tags)
        elif line.startswith("gh release list"):
            out = json.dumps([{"tagName": "v1.1.0", "isDraft": self.draft}])
        elif line.startswith("gh run list"):
            out = json.dumps([
                {"workflowName": "linux", "status": "completed", "conclusion": "failure", "createdAt": "2026-01-01"},
                {"workflowName": "linux", "status": self.status, "conclusion": self.conclusion, "createdAt": "2026-01-02"}])
        elif line.startswith("gh release view v1.1.0"):
            out = json.dumps({"isDraft": self.draft, "assets": [{"name": a} for a in self.assets]})
        elif line.startswith("gh release view"):
            out = json.dumps({"tagName": "v1.0.0" if self.draft else "v1.1.0"})
        elif line.startswith("gh release edit"):
            self.edits.append(args)
            self.notes = input_bytes
            self.draft = False
        elif line.startswith("gh release create"):
            self.creates.append(args)
        return 0, out, ""


class ReleaseTest(unittest.TestCase):
    """`/dbv-ship` no termina con un borrador."""

    def call(self, github, *args):
        """Ejecuta el script contra el GitHub simulado. Devuelve (código, salida)."""
        output = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            changelog = Path(tmp) / "CHANGELOG.md"
            changelog.write_text("## [1.1.0] - 2026-01-02\n- Novedad\n", encoding="utf-8")
            original, argv = release.run, sys.argv
            release.run, sys.argv = github.run, ["x", "v1.1.0", "--changelog", str(changelog), *args]
            try:
                with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                    code = release.main()
            finally:
                release.run, sys.argv = original, argv
        return code, output.getvalue()

    def test_create_does_not_accept_a_draft_as_done(self):
        code, output = self.call(FakeGitHub(draft=True), "--create")
        self.assertEqual(code, 1)
        self.assertIn("BORRADOR", output)

    def test_create_skips_a_published_release(self):
        self.assertEqual(self.call(FakeGitHub(draft=False), "--create")[0], 0)

    def test_publish_leaves_it_as_latest_with_notes(self):
        github = FakeGitHub()
        code, _ = self.call(github, "--publish", "--expect", ".msi")
        self.assertEqual(code, 0)
        self.assertFalse(github.draft)
        self.assertIn("--latest", github.edits[0])
        self.assertIn("Novedad", github.notes.decode("utf-8"))

    def test_keep_notes(self):
        github = FakeGitHub()
        self.call(github, "--publish", "--keep-notes")
        self.assertIsNone(github.notes)

    def test_publish_waits_for_ci_and_assets(self):
        for github, extra in ((FakeGitHub(conclusion="failure"), ()), (FakeGitHub(status="in_progress", conclusion=""), ()),
                              (FakeGitHub(), ("--expect", ".msi,.dmg"))):
            code, _ = self.call(github, "--publish", *extra)
            self.assertEqual(code, 1)
            self.assertTrue(github.draft)

    def test_an_old_version_is_not_marked_latest(self):
        github = FakeGitHub(tags=("v1.1.0", "v2.0.0"))
        self.assertEqual(self.call(github, "--publish")[0], 0)
        self.assertIn("--latest=false", github.edits[0])


class OwnershipTest(unittest.TestCase):
    """La raíz es del proyecto; `dbv-specs-ops/`, del framework."""

    FRAMEWORK = "# Changelog — dbv-specs-ops\n## [3.2.0] - 2026-10-29\n"
    APP = "# Changelog — Mi App\n## [1.0.0] - 2026-01-01\n"

    def warnings(self, files):
        """Avisos de propiedad en un proyecto temporal con esos ficheros."""
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in {"dbv-specs-ops/docs/MASTER_PROMPT.md": "x", **files}.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            messages = [f.message for f in audit.check_ownership(Path(tmp))]
        return messages

    def test_broken_links_only_block_in_project_files(self):
        """Un enlace roto del framework instalado avisa; en un fichero del proyecto, falla."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = root / "dbv-specs-ops" / "docs"
            docs.mkdir(parents=True)
            (docs / "MASTER_PROMPT.md").write_text("# Reglas\n", encoding="utf-8")
            casos = {docs / "BENCHMARKS.md": "warn", docs / "SPECIFICATIONS.md": "error", root / "README.md": "error"}
            for ruta, nivel in casos.items():
                ruta.write_text("[x](./no-existe.md)\n", encoding="utf-8")
                with self.subTest(ruta=ruta.name):
                    self.assertEqual([h.level for h in audit.check_links([ruta], root)], [nivel])

    def test_separated_is_fine(self):
        self.assertEqual(self.warnings({"CHANGELOG.md": self.APP, "dbv-specs-ops/CHANGELOG.md": self.FRAMEWORK,
                                        "README.md": "# Mi App\n"}), [])

    def test_project_history_inside_the_framework(self):
        self.assertEqual(len(self.warnings({"dbv-specs-ops/CHANGELOG.md": self.APP})), 1)

    def test_mixed_histories(self):
        mixed = self.FRAMEWORK + "## [1.0.0] — 2026-01-01\n"
        self.assertIn("mezclado", self.warnings({"CHANGELOG.md": self.APP, "dbv-specs-ops/CHANGELOG.md": mixed})[0])

    def test_framework_readme_at_the_root(self):
        self.assertIn("README.md", self.warnings({"README.md": "# ⚡ dbv-specs-ops\n"})[0])


if __name__ == "__main__":
    unittest.main()
