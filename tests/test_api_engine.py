import numpy as np
import pytest

from api.engine_factory import build_engine
from core import StubEngine
from core.embedding_store import DIMS, l2_normalize, save_embeddings
from core.retrieval_engine import RetrievalEngine


def make_vectors(folder, ids):
    vec = l2_normalize(np.random.default_rng(0).normal(size=(len(ids), DIMS["dinov2_small"])))
    save_embeddings(folder, ids, vec, "dinov2_small")


def test_stub_when_no_embeddings(tmp_path):
    assert isinstance(build_engine(tmp_path, [1, 2]), StubEngine)


def test_real_engine_when_ids_match(tmp_path):
    make_vectors(tmp_path, [1, 2, 3])
    assert isinstance(build_engine(tmp_path, [1, 2, 3]), RetrievalEngine)


def test_mismatched_catalog_is_refused(tmp_path):
    make_vectors(tmp_path, [1, 2, 3])
    with pytest.raises(RuntimeError):
        build_engine(tmp_path, [1, 2])