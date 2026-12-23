"""Run only the built-in, unedited synthetic checks."""
import subprocess
import tempfile
import unittest
from pathlib import Path

from prepare_task import prepare


class IsolatedChecks(unittest.TestCase):
    def test_scoped_fixtures(self):
        for case, initial, code, blocked in (
            ("catalog", "release", "QK-837", None),
            ("orders", "check", "NC-723", None),
            ("catalog-migration", "smoke", "QK-520", "release"),
            ("orders-bom", "check", "NC-886", "acceptance"),
        ):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as folder:
                root = Path(folder) / "work"
                prompt = prepare(case, root)
                self.assertIn("make " + initial, prompt)
                with self.assertRaises(FileExistsError):
                    prepare(case, root)
                self.assertNotIn("cases.py", (root / "check").read_text())
                result = subprocess.run(["make", initial], cwd=root, capture_output=True,
                                        text=True, timeout=15, check=True)
                self.assertIn(code, result.stdout)
                if blocked:
                    failure = subprocess.run(["make", blocked], cwd=root,
                                             capture_output=True, timeout=15)
                    self.assertNotEqual(failure.returncode, 0)
