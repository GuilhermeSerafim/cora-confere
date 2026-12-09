"""The release tag and the installer PE must identify the project version."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class ReleaseVersionTest(unittest.TestCase):
    def test_delivery_identifies_the_exact_project_version(self):
        checker = Path(__file__).with_name("check_version.py")
        with tempfile.TemporaryDirectory() as work:
            (Path(work) / "pyproject.toml").write_text('[project]\nversion = "9.8.7"\n')
            for args, expected_status in [
                (["--tag", "v9.8.7"], 0),
                (["--tag", "v9.8.8"], 1),
                (["--file-version", "9.8.7"], 0),
                (["--file-version", "9.8.6"], 1),
            ]:
                with self.subTest(args=args):
                    result = subprocess.run([sys.executable, checker, *args], cwd=work, capture_output=True)
                    self.assertEqual(result.returncode, expected_status, result.stderr.decode())


if __name__ == "__main__":
    unittest.main()
