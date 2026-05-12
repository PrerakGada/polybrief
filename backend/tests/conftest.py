import os
import tempfile
from pathlib import Path
import pytest

os.environ["POLYBRIEF_DATA_DIR"] = tempfile.mkdtemp(prefix="polybrief-test-")


@pytest.fixture(autouse=True, scope="session")
def _init_db_for_tests():
    from app.db import init_db
    init_db()
    yield


@pytest.fixture
def fixtures_dir() -> Path:
    return Path(__file__).parent / "fixtures"
