import subprocess
import sys
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("changes.py")


class ChangeSelection(unittest.TestCase):
    def selection(self, *paths):
        completed = subprocess.run(
            [sys.executable, str(SCRIPT)],
            input=b"\0".join(path.encode() for path in paths) + b"\0",
            capture_output=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr.decode())
        return set(completed.stdout.decode().splitlines())

    def test_only_documentation(self):
        self.assertEqual(self.selection("docs/context/anotação.md", "README.md"),
                         {"demo=false", "landing=false", "package=false"})

    def test_demo_source_and_tests(self):
        self.assertEqual(self.selection("paxpro_demo/paxpro.py", "tests/test_criacao.py"),
                         {"demo=true", "landing=false", "package=false"})

    def test_landing_with_whitespace_in_path(self):
        self.assertEqual(self.selection("landing/public/nova imagem.png"),
                         {"demo=false", "landing=true", "package=false"})

    def test_python_dependencies_require_packaging(self):
        self.assertEqual(self.selection("pyproject.toml"),
                         {"demo=true", "landing=false", "package=true"})

    def test_packaging_and_landing_in_same_change(self):
        self.assertEqual(self.selection("packaging/build.ps1", "landing/app/page.tsx"),
                         {"demo=true", "landing=true", "package=true"})

    def test_pipeline_change_exercises_all_checks(self):
        self.assertEqual(self.selection(".github/workflows/ci.yml"),
                         {"demo=true", "landing=true", "package=true"})


if __name__ == "__main__":
    unittest.main()
