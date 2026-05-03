import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend import app
from backend import api_common


@pytest.fixture()
def client(tmp_path):
    db_path = tmp_path / "test_database.db"
    app.config.update(TESTING=True, SECRET_KEY="test-secret-key")
    api_common.DB_PATH = str(db_path)
    api_common.init_db()
    with app.test_client() as client:
        yield client
