"""A2 tests: preprocessing, embedding files, and row alignment with the catalog."""
import io
import os
import sqlite3
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from core.embedding_store import (
    DIMS,
    l2_normalize,
    load_embeddings,
    save_embeddings,
    validate,
)
from core.preprocessing import SIZE, preprocess

DATA = Path(os.environ.get("DATA_DIR", "data"))
EMB = Path(os.environ.get("EMBEDDINGS_DIR", DATA / "embeddings"))
DB = Path(os.environ.get("DB_PATH", DATA / "catalog_full.db"))
IMAGES = Path(os.environ.get("IMAGES_DIR", DATA / "images_full"))


def _png_bytes(size=(60, 30), color=(200, 10, 10), mode="RGB"):
    buf = io.BytesIO()
    Image.new(mode, size, color).save(buf, "PNG")
    return buf.getvalue()


def test_preprocess_shape_dtype_and_bytes_input():
    arr = preprocess(_png_bytes())
    assert arr.shape == (3, SIZE, SIZE) and arr.dtype == np.float32
    assert np.isfinite(arr).all()


def test_preprocess_pads_with_white_not_crop():
    arr = preprocess(_png_bytes(size=(100, 20), color=(0, 0, 0)))
    # top-left corner is padding (white) -> large positive value after normalisation
    assert arr[:, 0, 0].min() > 2.0
    # centre is the black image -> large negative value
    assert arr[:, SIZE // 2, SIZE // 2].max() < -1.5


def test_preprocess_transparent_pixels_become_white():
    arr = preprocess(_png_bytes(size=(40, 40), color=(0, 0, 0, 0), mode="RGBA"))
    assert arr.min() > 2.0  # everything white


def test_preprocess_rejects_garbage():
    with pytest.raises(ValueError):
        preprocess(b"this is not an image")


def test_store_roundtrip_and_validation(tmp_path):
    rng = np.random.default_rng(0)
    ids = np.array([5, 3, 9], dtype=np.int64)
    vec = l2_normalize(rng.normal(size=(3, DIMS["dinov2_small"])))
    save_embeddings(tmp_path, ids, vec, "dinov2_small")
    ids2, vec2 = load_embeddings(tmp_path, "dinov2_small")
    assert np.array_equal(ids, ids2) and np.allclose(vec, vec2)
    with pytest.raises(ValueError):
        validate(ids, vec * 2, "dinov2_small")          # not normalised
    with pytest.raises(ValueError):
        validate(ids, vec[:, :10], "dinov2_small")      # wrong dimension
    with pytest.raises(ValueError):
        validate(np.array([1, 1, 2], dtype=np.int64), vec, "dinov2_small")  # duplicate ids


MODELS_PRESENT = [m for m in DIMS if (EMB / f"{m}.npy").exists()]
needs_files = pytest.mark.skipif(not (EMB / "ids.npy").exists() or not DB.exists() or not MODELS_PRESENT,
                                 reason="embeddings or catalog not available")


@needs_files
@pytest.mark.parametrize("model", MODELS_PRESENT)
def test_embeddings_follow_the_contract_and_the_catalog(model):
    ids, _ = load_embeddings(EMB, model)  # validates dtype, shape, norm
    con = sqlite3.connect(DB)
    db_ids = [r[0] for r in con.execute("SELECT id FROM products ORDER BY id")]
    con.close()
    assert ids.tolist() == db_ids[: len(ids)]
    assert len(ids) == len(db_ids) or len(ids) < len(db_ids)  # a --limit run is allowed


@needs_files
@pytest.mark.parametrize("model", MODELS_PRESENT)
def test_row_alignment_by_recomputing_a_few_vectors(model):
    """Row i must really be the vector of product ids[i]: recompute 5 and compare."""
    ort = pytest.importorskip("onnxruntime")
    onnx_path = EMB / f"{model}.onnx"
    if not onnx_path.exists():
        pytest.skip("onnx file not available")
    ids, vec = load_embeddings(EMB, model)
    session = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
    con = sqlite3.connect(DB)
    for row in np.random.default_rng(1).choice(len(ids), size=5, replace=False):
        (path,) = con.execute("SELECT image_path FROM products WHERE id=?", (int(ids[row]),)).fetchone()
        out = session.run(None, {"input": preprocess(IMAGES / path)[None]})[0]
        out = l2_normalize(out)[0]
        assert float(out @ vec[row]) > 0.999
    con.close()
