"""Casos del guardarraíl en los dos formatos (Claude Code y Antigravity)."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

GUARD = Path(__file__).resolve().parent.parent / "scripts" / "guard.py"
sk = "sk-" + "a1B2c3D4e5" * 4
gh = "ghp_" + "a1B2c3D4e5" * 4
# (nombre, herramienta, argumentos, ¿debe bloquear?)
CASES = [
    ("write ruff.toml","Write",{"file_path":"C:\\p\\ruff.toml","content":"x"},1),
    ("settings","Edit",{"file_path":"C:\\p\\.claude\\settings.json","old_string":"a","new_string":"b"},1),
    ("framework script","Write",{"file_path":"C:/p/dbv-specs-ops/scripts/x.py","content":"x"},1),
    ("normal","Write",{"file_path":"src/a.py","content":"print(1)"},0),
    ("bash no-verify","Bash",{"command":"git commit --no-verify -m x"},1),
    ("bash commit -n","Bash",{"command":"git commit -n -m x"},1),
    ("bash commit -nm","Bash",{"command":"git commit -nm x"},1),
    ("git log -n","Bash",{"command":"git log -n 5"},0),
    ("push -n dry-run","Bash",{"command":"git push -n"},0),
    ("hooksPath","Bash",{"command":"git -c core.hooksPath=/dev/null commit -m x"},1),
    ("PowerShell no-verify","PowerShell",{"command":"git commit --no-verify -m x"},1),
    ("msg mentions flag","Bash",{"command":"git commit -m 'docs: explain --no-verify'"},0),
    ("write secret","Write",{"file_path":"a.py","content":"k='"+gh+"'"},1),
    ("write sk","Write",{"file_path":"a.py","content":"k='"+sk+"'"},1),
    ("edit REMOVES secret","Edit",{"file_path":"a.py","old_string":"k='"+gh+"'","new_string":"k=os.environ['K']"},0),
    ("edit text mentions path","Edit",{"file_path":"README.md","old_string":"x","new_string":"see config/ruff.toml"},0),
]

ANTIGRAVITY_NAMES = {"Write": "write_file", "Edit": "edit_file"}


class GuardTest(unittest.TestCase):
    """Ni deja pasar lo prohibido ni estorba en lo legítimo."""

    def blocked(self, call):
        """True si el guardarraíl deniega la llamada."""
        result = subprocess.run([sys.executable, "-I", str(GUARD)], input=json.dumps(call).encode("utf-8"),
                                capture_output=True, check=False)
        return result.returncode == 2 or b'"deny"' in result.stdout

    def test_cases(self):
        for name, tool, args, expected in CASES:
            calls = {"claude": {"tool_name": tool, "tool_input": args},
                     "antigravity": {"toolCall": {"name": ANTIGRAVITY_NAMES.get(tool, "run_command"), "args": args}}}
            for platform, call in calls.items():
                with self.subTest(name=name, platform=platform):
                    self.assertEqual(self.blocked(call), bool(expected))

    def test_antigravity_real_schema(self):
        """Nombres de campo reales de Antigravity (Path, Content, Target, Replacement, Edits, CommandLine)."""
        real_cases = [
            ("write_file ruff.toml", "write_file", {"Path": "C:/p/ruff.toml", "Content": "x"}, 1),
            ("write_file secret", "write_file", {"Path": "C:/p/a.py", "Content": "k='" + sk + "'"}, 1),
            ("edit_file removes secret (Target)", "edit_file",
             {"Path": "C:/p/a.py", "Target": "k='" + sk + "'", "Replacement": "k=os.environ['K']"}, 0),
            ("edit_file removes secret (Edits)", "edit_file",
             {"Path": "C:/p/a.py", "Edits": [{"Target": "k='" + gh + "'", "Replacement": "k=os.environ['K']"}]}, 0),
            ("edit_file adds secret", "edit_file",
             {"Path": "C:/p/a.py", "Target": "k=None", "Replacement": "k='" + sk + "'"}, 1),
            ("run_command no-verify", "run_command", {"CommandLine": "git commit --no-verify -m x"}, 1),
        ]
        for name, tool, args, expected in real_cases:
            call = {"toolCall": {"id": "toolu_01", "name": tool, "args": args}, "hookEventName": "PreToolUse"}
            with self.subTest(name=name):
                self.assertEqual(self.blocked(call), bool(expected))


if __name__ == "__main__":
    unittest.main()
