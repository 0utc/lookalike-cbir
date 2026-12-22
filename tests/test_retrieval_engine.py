"""A3 tests with synthetic vectors and a fake embedder (no ONNX file, no catalog needed)."""
import io
import json

import numpy as np
import pytest
from PIL import Image

from core.embedding_store import DIMS, l2_normalize, save_embeddings
from core.retrieval_engine import RetrievalEngine

MODEL = "dinov2_small"
D = DIMS[MODEL]


def _png(color):
    buf = io.BytesIO()
    Image.new("RGB", (32, 32), color).save(buf, "PNG")
    return buf.getvalue()


class FakeEmbedder:
    """Maps a flat-colour image to a fixed vector; unreadable bytes raise ValueError."""

    def __init__(self, table):
        self.table = table

    def embed(self, image):
        try:
            color = Image.open(io.BytesIO(image)).convert("RGB").getpixel((0, 0))
        except Exception as exc:
            raise ValueError("cannot decode image") from exc
        return self.table[color]


@pytest.fixture()
def setup(tmp_path):
    rng = np.random.default_rng(0)
    vec = l2_normalize(rng.normal(size=(6, D)))
    ids = np.array([10, 20, 30, 40, 50, 60], dtype=np.int64)
    save_embeddings(tmp_path, ids, vec, MODEL)
    table = {(255, 0, 0): vec[2], (0, 255, 0): vec[4], (0, 0, 255): l2_normalize(rng.normal(size=(1, D)))[0]}
    engine = RetrievalEngine(tmp_path, embedders={MODEL: FakeEmbedder(table)})
    return engine, vec, tmp_path


def test_exact_match_is_ranked_first_with_score_one(setup):
    engine, _, _ = setup
    out = engine.search(_png((255, 0, 0)), top_k=3, model=MODEL)
    assert out.hits[0].id == 30 and out.hits[0].score == 1.0
    assert len(out.hits) == 3 and not out.no_relevant_result
    assert [h.score for h in out.hits] == sorted([h.score for h in out.hits], reverse=True)
    assert all(0.0 <= h.score <= 1.0 for h in out.hits)


def test_candidate_ids_restrict_results(setup):
    engine, _, _ = setup
    out = engine.search(_png((255, 0, 0)), top_k=5, model=MODEL, candidate_ids=[10, 50, 999])
    assert {h.id for h in out.hits} == {10, 50}
    assert engine.search(_png((255, 0, 0)), model=MODEL, candidate_ids=[999]).hits == []


def test_threshold_gives_no_relevant_result(setup):
    engine, _, tmp = setup
    (tmp / "thresholds.json").write_text(json.dumps({MODEL: 0.99}))
    engine2 = RetrievalEngine(tmp, embedders=engine._embedders)
    assert not engine2.search(_png((255, 0, 0)), model=MODEL).no_relevant_result  # score 1.0
    out = engine2.search(_png((0, 0, 255)), model=MODEL)                          # random vector
    assert out.no_relevant_result and out.hits == [] and out.threshold == 0.99


def test_errors(setup):
    engine, _, _ = setup
    with pytest.raises(ValueError):
        engine.search(_png((255, 0, 0)), model="resnet")      # unknown model
    with pytest.raises(ValueError):
        engine.search(_png((255, 0, 0)), model="mobilenet_v2")  # known but no vectors loaded
    with pytest.raises(ValueError):
        engine.search(b"not an image", model=MODEL)


def test_add_update_remove_and_persistence(setup):
    engine, _, tmp = setup
    assert engine.size() == 6
    engine.add_or_update(70, _png((0, 255, 0)))       # new product
    assert engine.size() == 7
    assert engine.search(_png((0, 255, 0)), top_k=2, model=MODEL).hits[0].score == 1.0
    engine.add_or_update(10, _png((0, 0, 255)))       # update existing product
    assert engine.size() == 7
    engine.remove(20)
    engine.remove(12345)                              # unknown id: nothing happens
    assert engine.size() == 6
    reloaded = RetrievalEngine(tmp, embedders=engine._embedders)  # files were saved
    assert reloaded.size() == 6 and 20 not in reloaded.ids.tolist() and 70 in reloaded.ids.tolist()


def test_same_interface_as_stub():
    from core.stub_engine import StubEngine

    for name in ("search", "add_or_update", "remove", "size"):
        assert callable(getattr(RetrievalEngine, name)) and callable(getattr(StubEngine, name))


def test_numpy_fallback_gives_same_ranking(setup, monkeypatch):
    engine, _, tmp = setup
    import core.retrieval_engine as module

    monkeypatch.setattr(module, "faiss", None)
    engine2 = RetrievalEngine(tmp, embedders=engine._embedders)
    a = engine.search(_png((255, 0, 0)), top_k=6, model=MODEL).hits
    b = engine2.search(_png((255, 0, 0)), top_k=6, model=MODEL).hits
    assert [h.id for h in a] == [h.id for h in b]


def test_onnx_embedder_with_a_tiny_real_onnx_model(tmp_path):
    """Checks the real onnxruntime path: input/embedding names, dynamic batch, normalisation."""
    onnx = pytest.importorskip("onnx")
    from onnx import TensorProto, helper

    from core.onnx_embedder import OnnxEmbedder

    # global average pool over H,W then flatten -> (B, 3); stands in for a real backbone
    graph = helper.make_graph(
        [helper.make_node("GlobalAveragePool", ["input"], ["pooled"]),
         helper.make_node("Flatten", ["pooled"], ["embedding"], axis=1)],
        "tiny",
        [helper.make_tensor_value_info("input", TensorProto.FLOAT, ["batch", 3, 224, 224])],
        [helper.make_tensor_value_info("embedding", TensorProto.FLOAT, ["batch", 3])])
    model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 17)])
    model.ir_version = 8
    path = tmp_path / "dinov2_small.onnx"
    onnx.save(model, str(path))
    emb = OnnxEmbedder(path, "dinov2_small")
    v = emb.embed(_png((200, 30, 30)))
    assert v.shape == (3,) and abs(float(np.linalg.norm(v)) - 1.0) < 1e-5
    with pytest.raises(ValueError):
        emb.embed(b"garbage")
