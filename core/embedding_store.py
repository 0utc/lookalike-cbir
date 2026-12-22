"""Read/write the embedding files defined in docs/CONTRACT_EMBEDDINGS.md.

Files in one folder:  ids.npy (N,) int64   and   <model>.npy (N, D) float32.
Row i of <model>.npy is the vector of product ids[i]; vectors are L2-normalised.
"""
from pathlib import Path

import numpy as np

DIMS = {"mobilenet_v2": 1280, "dinov2_small": 384}


def l2_normalize(vectors: np.ndarray) -> np.ndarray:
    """Return float32 vectors with unit L2 norm (zero vectors are left unchanged)."""
    v = np.asarray(vectors, dtype=np.float32)
    norms = np.linalg.norm(v, axis=1, keepdims=True)
    return (v / np.maximum(norms, 1e-12)).astype(np.float32)


def validate(ids: np.ndarray, vectors: np.ndarray, model: str) -> None:
    """Raise ValueError if the pair (ids, vectors) breaks the contract."""
    if model not in DIMS:
        raise ValueError(f"unknown model: {model}")
    if ids.ndim != 1 or ids.dtype != np.int64:
        raise ValueError("ids must be a 1-D int64 array")
    if len(np.unique(ids)) != len(ids):
        raise ValueError("ids must be unique")
    if vectors.ndim != 2 or vectors.dtype != np.float32:
        raise ValueError("vectors must be a 2-D float32 array")
    if vectors.shape != (len(ids), DIMS[model]):
        raise ValueError(f"expected shape {(len(ids), DIMS[model])}, got {vectors.shape}")
    if not np.isfinite(vectors).all():
        raise ValueError("vectors contain NaN or inf")
    if not np.allclose(np.linalg.norm(vectors, axis=1), 1.0, atol=1e-3):
        raise ValueError("vectors are not L2-normalised")


def save_embeddings(folder, ids, vectors, model: str) -> None:
    """Validate and save ids.npy and <model>.npy in `folder`."""
    folder = Path(folder)
    ids = np.asarray(ids, dtype=np.int64)
    vectors = np.asarray(vectors, dtype=np.float32)
    validate(ids, vectors, model)
    folder.mkdir(parents=True, exist_ok=True)
    ids_path = folder / "ids.npy"
    if ids_path.exists() and not np.array_equal(np.load(ids_path), ids):
        raise ValueError("ids.npy already exists with different ids; use a new folder")
    np.save(ids_path, ids)
    np.save(folder / f"{model}.npy", vectors)


def load_embeddings(folder, model: str):
    """Load and validate (ids, vectors) for one model."""
    folder = Path(folder)
    ids = np.load(folder / "ids.npy")
    vectors = np.load(folder / f"{model}.npy")
    validate(ids, vectors, model)
    return ids, vectors
