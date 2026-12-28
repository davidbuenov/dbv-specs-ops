"""Paquete de revisión: el diff y la segunda opinión sobre un plan."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


class TestReviewPacket(unittest.TestCase):
    """Se ejecuta en un proyecto de prueba, con el framework en su subcarpeta."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.proyecto = Path(self.tmp.name)
        self.framework = self.proyecto / "dbv-specs-ops"
        (self.framework / "scripts").mkdir(parents=True)
        shutil.copy(RAIZ / "scripts" / "review-packet.py", self.framework / "scripts")
        shutil.copytree(RAIZ / "docs" / "subtasks", self.framework / "docs" / "subtasks")
        (self.framework / "docs" / "SPECIFICATIONS.md").write_text("# Spec\n\n- REQ-01: cobrar\n", encoding="utf-8")
        (self.framework / "memory.md").write_text("## 🚫 Rejection Memory\n- REJECTED-01: usar XML\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(self.proyecto)], check=True, capture_output=True)

    def run_packet(self, *args):
        """Resultado de ejecutar el script en el proyecto."""
        return subprocess.run([sys.executable, str(self.framework / "scripts" / "review-packet.py"), *args], cwd=self.proyecto,
                              capture_output=True, text=True, encoding="utf-8", check=False)

    def test_plan_reune_el_contexto(self):
        (self.framework / "implementation_plan.md").write_text("# Plan\n1. [REQ-01] Cobrar\n```py\nx\n```\n", encoding="utf-8")
        salida = self.run_packet("--plan")
        self.assertEqual(salida.returncode, 0, salida.stderr)
        for trozo in ("REQ-01: cobrar", "REJECTED-01", "1. [REQ-01] Cobrar", "Si te dan un plan", "````markdown"):
            self.assertIn(trozo, salida.stdout)

    def test_plan_que_no_existe(self):
        salida = self.run_packet("--plan", "otro.md")
        self.assertEqual(salida.returncode, 2)
        self.assertIn("otro.md", salida.stderr)

    def test_diff_sigue_igual(self):
        (self.proyecto / "app.py").write_text("x = 1\n", encoding="utf-8")
        salida = self.run_packet()
        self.assertEqual(salida.returncode, 0, salida.stderr)
        self.assertIn("+x = 1", salida.stdout)
        self.assertNotIn("Segunda opinión", salida.stdout.splitlines()[0])

    def test_avisa_de_un_secreto_en_el_plan(self):
        (self.proyecto / "implementation_plan.md").write_text("api_key = '" + "a1" * 10 + "'\n", encoding="utf-8")
        self.assertIn("Posible secreto", self.run_packet("--plan").stderr)


if __name__ == "__main__":
    unittest.main()
