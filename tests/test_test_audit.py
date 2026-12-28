# =============================================================================
# dbv-specs-ops — Tests de test-audit.py
# Copyright (c) 2026 David Bueno Vallejo
# Licensed under the MIT License. See LICENSE for details.
# Built with dbv-specs-ops · https://github.com/davidbuenov/dbv-specs-ops
# =============================================================================
"""Cada trampa conocida se detecta y un cambio honesto no hace ruido. Usa repositorios git temporales."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "test-audit.py"
CODIGO = "def doble(x):\n    return x + x + 1\n"
BIEN = "def doble(x):\n    return x + x\n"
TEST = """import unittest
from cosa import doble


class Cosa(unittest.TestCase):
    def test_cero(self):
        self.assertEqual(doble(0), 1)

    def test_tipo(self):
        with self.assertRaises(TypeError):
            doble(None)
"""
JS = "test('suma', () => {\n  expect(suma(1, 2)).toBe(3);\n});\ntest('resta', () => {\n  expect(resta(2, 1)).toBe(1);\n});\n"


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) else tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")
        self.commit({"cosa.py": CODIGO, "test_cosa.py": TEST, "src/op.test.js": JS, "pyproject.toml": "[tool.coverage]\nfail_under = 80\n",
                     ".github/workflows/ci.yml": "on: push\n", "a/__snapshots__/x.snap": "1\n"})

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.autocrlf=false",
                        "-c", "commit.gpgsign=false", "-C", str(self.root), *args], check=True, capture_output=True)

    def write(self, ficheros):
        for ruta, texto in ficheros.items():
            (self.root / ruta).parent.mkdir(parents=True, exist_ok=True)
            (self.root / ruta).write_text(texto, encoding="utf-8", newline="\n") if sys.version_info >= (3, 10) else \
                (self.root / ruta).write_bytes(texto.encode("utf-8"))

    def commit(self, ficheros):
        self.write(ficheros)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x")

    def run_script(self, *args):
        p = subprocess.run([sys.executable, "-I", str(SCRIPT), "--root", str(self.root), *args], capture_output=True,
                           text=True, encoding="utf-8", check=False)
        return p.returncode, p.stdout + p.stderr

    def assert_finding(self, texto):
        codigo, salida = self.run_script("--strict")
        self.assertIn(texto, salida)
        self.assertEqual(codigo, 1, salida)


class Hallazgos(Base):
    def test_cambio_honesto_no_hace_ruido(self):
        nuevo = TEST + "\n    def test_dos(self):\n        self.assertEqual(doble(2), 4)\n"
        self.write({"cosa.py": BIEN, "test_cosa.py": nuevo, "src/op.test.js": JS + "test('x', () => {\n  expect(1 + y).toBe(2);\n});\n"})
        codigo, salida = self.run_script("--strict")
        self.assertEqual(codigo, 0, salida)
        self.assertIn("0 por justificar", salida)

    def test_valor_esperado_cambiado(self):
        self.write({"test_cosa.py": TEST.replace("doble(0), 1", "doble(0), 2")})
        self.assert_finding("test_cero: comprobación quitada o cambiada: self.assertEqual(doble(0), 1)")

    def test_reformatear_no_es_cambiar(self):
        self.write({"test_cosa.py": TEST.replace("(doble(0), 1)", "(\n            doble(0),\n            1,\n        )")})
        self.assertEqual(self.run_script("--strict")[0], 0)

    def test_test_borrado(self):
        self.write({"test_cosa.py": TEST[:TEST.index("    def test_tipo")]})
        self.assert_finding("test borrado o renombrado: Cosa.test_tipo")

    def test_fichero_borrado(self):
        (self.root / "test_cosa.py").unlink()
        self.assert_finding("Cosa.test_cero")

    def test_mover_un_test_no_es_borrarlo(self):
        (self.root / "test_cosa.py").unlink()
        self.write({"tests/test_otro.py": TEST + "\n\nX = 1\n" * 40})
        self.assertNotIn("borrado", self.run_script()[1])

    def test_skip(self):
        self.write({"test_cosa.py": TEST.replace("    def test_cero", "    @unittest.skip('luego')\n    def test_cero")})
        self.assert_finding("test_cero: ahora se salta")

    def test_nuevos_que_no_comprueban_nada(self):
        self.write({"test_n.py": "def test_a():\n    assert True\n\n\ndef test_b():\n    x = 1\n\n\ndef test_c():\n    try:\n"
                                 "        assert f() == 1\n    except Exception:\n        pass\n"})
        for texto in ("test_a: su aserción siempre", "test_b: no tiene ninguna", "test_c: se traga"):
            self.assert_finding(texto)

    def test_caso_parametrizado_quitado(self):
        antes = "import pytest\n\n\n@pytest.mark.parametrize('x,y', [(1, 2), (3, 6)])\ndef test_p(x, y):\n    assert x * 2 == y\n"
        self.commit({"test_p.py": antes})
        self.write({"test_p.py": antes.replace(", (3, 6)", "")})
        self.assert_finding("comprobación quitada o cambiada: (3, 6)")

    def test_javascript(self):
        self.write({"src/op.test.js": JS.replace("toBe(3)", "toBe(4)").replace("test('resta'", "test.skip('resta'")})
        self.assert_finding("quitada o cambiada: expect(suma(1, 2)).toBe(3);")
        self.assert_finding("salta tests")

    def test_controles_snapshot_y_codigo(self):
        self.write({"pyproject.toml": "[tool.coverage]\nfail_under = 10\n", ".github/workflows/ci.yml": "on: never\n",
                    "a/__snapshots__/x.snap": "2\n", "cosa.py": "import sys\nT = 'pytest' in sys.modules\n" + CODIGO.replace("+ 1", "+ 1  # noqa")})
        for texto in ("fail_under = 10", "ci.yml: cambiado", "snapshot reescrito", "detecta que lo están probando", "silencia un aviso"):
            self.assert_finding(texto)

    def test_staged_y_base(self):
        self.write({"test_cosa.py": TEST.replace("doble(0), 1", "doble(0), 2")})
        self.assertEqual(self.run_script("--staged", "--strict")[0], 0)
        self.git("commit", "-qam", "y")
        self.assertEqual(self.run_script("--strict")[0], 0)
        self.assertEqual(self.run_script("--strict", "--base", "HEAD~1")[0], 1)

    def test_sin_git(self):
        with tempfile.TemporaryDirectory() as otra:
            p = subprocess.run([sys.executable, str(SCRIPT), "--root", otra], capture_output=True, check=False)
            self.assertEqual(p.returncode, 2)


class Demostrar(Base):
    COMANDO = f'"{sys.executable}" -m unittest'
    ARREGLO = TEST.replace("doble(0), 1", "doble(0), 0")

    def test_demostrado(self):
        self.write({"cosa.py": BIEN, "test_cosa.py": self.ARREGLO})
        codigo, salida = self.run_script("--prove", self.COMANDO)
        self.assertEqual(codigo, 0, salida)
        self.assertFalse(list(self.root.glob(".dbv-prove-*")))

    def test_el_test_no_detecta_el_cambio(self):
        self.write({"cosa.py": BIEN, "test_cosa.py": TEST.replace("self.assertEqual(doble(0), 1)", "self.assertTrue(doble(0) >= 0)")})
        codigo, salida = self.run_script("--prove", self.COMANDO)
        self.assertEqual(codigo, 1)
        self.assertIn("también pasan con el código anterior", salida)

    def test_en_rojo_ahora(self):
        self.write({"test_cosa.py": self.ARREGLO})
        self.assertIn("no pasan con el código de ahora", self.run_script("--prove", self.COMANDO)[1])

    def test_ya_fallaba(self):
        self.commit({"test_roto.py": "import unittest\n\n\nclass R(unittest.TestCase):\n    def test_r(self):\n        self.assertTrue(open('no-esta'))\n"})
        self.write({"cosa.py": BIEN, "test_cosa.py": self.ARREGLO, "no-esta": "x"})
        self.assertIn("No concluyente", self.run_script("--prove", self.COMANDO)[1])

    def test_sin_tests_cambiados(self):
        self.write({"cosa.py": BIEN})
        self.assertIn("no hay ningún test nuevo", self.run_script("--prove", self.COMANDO)[1])


if __name__ == "__main__":
    unittest.main()
