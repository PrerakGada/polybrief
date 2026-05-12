import os
import tempfile
from pathlib import Path
import pytest

os.environ["POLYBRIEF_DATA_DIR"] = tempfile.mkdtemp(prefix="polybrief-test-")


@pytest.fixture
def fixtures_dir() -> Path:
    return Path(__file__).parent / "fixtures"
