import os
import tempfile
from pathlib import Path

# Point the app at a throwaway SQLite file for the whole test run.
# This runs at import time, before any test module imports app.database.
_test_db = Path(tempfile.gettempdir()) / "support_test.db"
if _test_db.exists():
    _test_db.unlink()  # start each run from a clean file

os.environ["DATABASE_URL"] = f"sqlite:///{_test_db.as_posix()}"