"""B3c: admin routes (auth, validation, create/update/delete, vector sync)."""
import numpy as np
import pytest
from conftest import build_client

from core.embedding_store import DIMS, l2_normalize, save_embeddings
from core.retrieval_engine import RetrievalEngine

URL = "/api/v1/admin/products"
AUTH = {"X-Admin-Token": "secret"}
FORM = {"name": "New chair", "category": "chair", "price": "59.9", "stock_quantity": "3"}


def create(client, data, **changes):
    return client.post(URL, headers=AUTH, data={**FORM, **changes},
                       files={"image": ("p.jpg", data, "image/jpeg")})


def uploaded(tmp_path):
    return list((tmp_path / "images" / "admin").glob("*"))


@pytest.mark.parametrize("headers", [{}, {"X-Admin-Token": "wrong"}])
def test_token_required(client, img, headers):
    for r in (client.post(URL, headers=headers, data=FORM, files={"image": ("p.jpg", img())}),
              client.put(f"{URL}/1", headers=headers, data={"name": "x"}),
              client.delete(f"{URL}/1", headers=headers)):
        assert r.status_code == 401 and r.json()["error"]["code"] == "unauthorized"
    assert client.get("/api/v1/health").json()["catalog_size"] == 20


def test_create(client, img, tmp_path):
    r = create(client, img("PNG"), brand="Acme")
    p = r.json()
    assert r.status_code == 201 and p["id"] == 21 and p["price"] == 59.9 and p["brand"] == "Acme"
    assert p["image_url"].endswith(".png") and client.get(p["image_url"]).status_code == 200
    assert client.get("/api/v1/health").json()["catalog_size"] == 21
    assert len(uploaded(tmp_path)) == 1


@pytest.mark.parametrize("changes", [{"name": "  "}, {"category": "boat"}, {"price": "-1"},
                                     {"price": "inf"}, {"stock_quantity": "-2"}])
def test_create_bad_fields(client, img, tmp_path, changes):
    r = create(client, img(), **changes)
    assert r.status_code == 422 and r.json()["error"]["code"] == "validation_error"
    assert not uploaded(tmp_path)


@pytest.mark.parametrize("data,status", [(b"hello", 415), (b"\xff\xd8\xffbad", 422),
                                         (b"\xff\xd8\xff" + b"0" * (5 * 1024 * 1024), 413)])
def test_create_bad_image(client, data, status):
    assert create(client, data).status_code == status


def test_create_requires_image(client):
    assert client.post(URL, headers=AUTH, data=FORM).status_code == 422


def test_update_fields_keeps_the_rest(client):
    before = client.get("/api/v1/products/3").json()
    p = client.put(f"{URL}/3", headers=AUTH, data={"price": "99"}).json()
    assert p["price"] == 99 and p["name"] == before["name"] and p["image_url"] == before["image_url"]


def test_update_image_replaces_the_uploaded_file(client, img, tmp_path):
    old = create(client, img()).json()
    new = client.put(f"{URL}/{old['id']}", headers=AUTH,
                     files={"image": ("n.webp", img("WEBP"))}).json()
    assert new["image_url"].endswith(".webp")
    assert [p.name for p in uploaded(tmp_path)] == [new["image_url"].split("/")[-1]]


def test_delete(client, img, tmp_path):
    pid = create(client, img()).json()["id"]
    assert client.delete(f"{URL}/{pid}", headers=AUTH).status_code == 204
    assert client.get(f"/api/v1/products/{pid}").status_code == 404
    assert not uploaded(tmp_path)


def test_unknown_product(client):
    assert client.put(f"{URL}/999", headers=AUTH, data={"name": "x"}).status_code == 404
    assert client.delete(f"{URL}/999", headers=AUTH).status_code == 404


def test_engine_failure_rolls_back(tmp_path, img):
    client = build_client(tmp_path)

    def fail(*_):
        raise ValueError("boom")

    # the router holds the engine object, so patching the class method reaches it
    from core import StubEngine
    original, StubEngine.add_or_update = StubEngine.add_or_update, fail
    try:
        with pytest.raises(ValueError):
            create(client, img())
    finally:
        StubEngine.add_or_update = original
    assert client.get("/api/v1/health").json()["catalog_size"] == 20 and not uploaded(tmp_path)


def test_vectors_are_saved_to_disk(tmp_path, img):
    """Real engine with a fake embedder: create and delete change the .npy files."""
    build_client(tmp_path)  # creates cat.db and images/
    model, folder = "dinov2_small", tmp_path / "emb"
    ids = list(range(1, 21))
    vectors = l2_normalize(np.random.default_rng(0).normal(size=(20, DIMS[model])))
    save_embeddings(folder, ids, vectors, model)

    class Fake:
        def embed(self, _):
            return vectors[0]

    from fastapi.testclient import TestClient

    from api.main import create_app
    from api.settings import Settings

    engine = RetrievalEngine(folder, embedders={model: Fake()})
    client = TestClient(create_app(Settings(tmp_path / "cat.db", tmp_path / "images", "secret"),
                                   search_engine=engine))
    assert create(client, img()).status_code == 201
    assert np.load(folder / "ids.npy").tolist() == ids + [21]
    assert client.delete(f"{URL}/21", headers=AUTH).status_code == 204
    assert np.load(folder / "ids.npy").tolist() == ids
