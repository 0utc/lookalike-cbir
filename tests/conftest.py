import sqlite3
import sys
from io import BytesIO
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from b2a_build_tiny import DDL  # noqa: E402

from api.main import create_app  # noqa: E402
from api.settings import Settings  # noqa: E402
from core import StubEngine  # noqa: E402


def build_client(tmp_path, threshold=0.0, empty=False):
    """20 products: 1-10 chairs, 11-20 shoes; odd ids have brand Acme; 5,10,15,20 out of stock."""
    (tmp_path / "images").mkdir()
    db = tmp_path / "cat.db"
    con = sqlite3.connect(db)
    con.executescript(DDL)
    ids = []
    if not empty:
        con.executemany("INSERT INTO categories VALUES (?,?,?,?)",
                        [(1, "chair", "Chairs", "Chaises"), (2, "shoes", "Shoes", "Chaussures")])
        now = "2026-01-01T00:00:00+00:00"
        rows = []
        for i in range(1, 21):
            cat = 1 if i <= 10 else 2
            rows.append((i, f"SRC{i}", f"{'Wooden chair' if cat == 1 else 'Red shoe'} {i}", cat,
                         "Acme" if i % 2 else None, "A nice item", 10.0 + i, "EUR",
                         0 if i % 5 == 0 else 10, f"{i:02d}/img{i}.jpg", now, now))
        con.executemany("INSERT INTO products (id,source_id,name,category_id,brand,description,price,"
                        "currency,stock_quantity,image_path,created_at,updated_at) "
                        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", rows)
        ids = list(range(1, 21))
    con.commit()
    con.close()
    app = create_app(Settings(db, tmp_path / "images", "secret"),
                     search_engine=StubEngine(ids=ids, threshold=threshold))
    return TestClient(app)


@pytest.fixture
def client(tmp_path):
    return build_client(tmp_path)


@pytest.fixture
def strict_client(tmp_path):
    return build_client(tmp_path, threshold=0.99)


@pytest.fixture
def empty_client(tmp_path):
    return build_client(tmp_path, empty=True)


@pytest.fixture
def img():
    def make(fmt="JPEG"):
        buf = BytesIO()
        Image.new("RGB", (32, 32), (200, 50, 50)).save(buf, fmt)
        return buf.getvalue()
    return make