"""Shared test setup: every test gets its own fresh copy of the sample database,
built by running the real setup_db.py, so tests never touch course_registration.db."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import database

CODE_DIR = Path(__file__).resolve().parent.parent
_template_dir = None


def sample_db() -> Path:
    """Run setup_db.py once in a temp folder and reuse the file it creates."""
    global _template_dir
    if _template_dir is None:
        _template_dir = Path(tempfile.mkdtemp(prefix="crs_template_"))
        subprocess.run(
            [sys.executable, str(CODE_DIR / "setup_db.py")],
            cwd=_template_dir, check=True, capture_output=True,
        )
    return _template_dir / "course_registration.db"


class DatabaseTestCase(unittest.TestCase):
    """Points database.DB at a private copy of the sample data for each test."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="crs_test_"))
        self.db_path = self._tmp / "test.db"
        shutil.copy(sample_db(), self.db_path)
        self._old_db = database.DB
        database.DB = str(self.db_path)

    def tearDown(self):
        database.DB = self._old_db
        shutil.rmtree(self._tmp, ignore_errors=True)

    # Sample-data ids (setup_db.py inserts them in this order)
    SWE311, SWE321, SWE331, ICS381, ICS343, ICS324, MATH201, SWE499 = range(1, 9)
    SARA, OMAR, NOURA, FAISAL = range(1, 5)
