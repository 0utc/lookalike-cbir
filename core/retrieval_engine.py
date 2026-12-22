"""Real search engine (A3): same interface as StubEngine (docs/CONTRACT_EMBEDDINGS.md).

- Catalog vectors come from the files made by A2 (ids.npy + <model>.npy).
- Query vectors are computed with ONNX Runtime (core/onnx_embedder.py).
- Similarity = cosine = inner product of L2-normalised vectors, exact search
  (FAISS IndexFlatIP when faiss is installed, NumPy otherwise: same results).
- "No relevant result": best score below a per-model threshold, read from
  <embeddings_dir>/thresholds.json (calibrated by the evaluation, B4).
  A missing threshold means 0.0 = the rule is disabled until calibration.
"""
import json
import threading
from pathlib import Path
from typing import Optional

import numpy as np

from core.embedding_store import DIMS, l2_normalize, load_embeddings, save_embeddings
from core.engine import MODELS, Hit, SearchOutput
from core.onnx_embedder import OnnxEmbedder

try:  # optional: exact FAISS index; NumPy gives the same answer
    import faiss
except ImportError:  # pragma: no cover
    faiss = None


class _ModelIndex:
    """Vectors of one model + an exact inner-product index."""

    def __init__(self, vectors: np.ndarray):
        self.vectors = np.ascontiguousarray(vectors, dtype=np.float32)
        self.index = None
        if faiss is not None and len(self.vectors):
            self.index = faiss.IndexFlatIP(self.vectors.shape[1])
            self.index.add(self.vectors)

    def top_k(self, query: np.ndarray, k: int):
        """Return (positions, scores) of the k best rows, best first."""
        k = min(k, len(self.vectors))
        if k == 0:
            return np.array([], dtype=np.int64), np.array([], dtype=np.float32)
        if self.index is not None:
            scores, pos = self.index.search(query[None], k)
            return pos[0], scores[0]
        scores = self.vectors @ query
        pos = np.argsort(-scores)[:k]
        return pos, scores[pos]

    def top_k_among(self, query: np.ndarray, rows: np.ndarray, k: int):
        """Same, restricted to the given row positions (used for candidate_ids)."""
        if len(rows) == 0:
            return np.array([], dtype=np.int64), np.array([], dtype=np.float32)
        scores = self.vectors[rows] @ query
        order = np.argsort(-scores)[:k]
        return rows[order], scores[order]


class RetrievalEngine:
    """Search engine over precomputed vectors. Thread-safe for add/remove/search."""

    def __init__(self, embeddings_dir, embedders: Optional[dict] = None, persist: bool = True):
        """embedders: optional {model: object with .embed(bytes)} (used by tests); by default
        the ONNX files in embeddings_dir are loaded lazily on the first query."""
        self.dir = Path(embeddings_dir)
        self.persist = persist
        self._lock = threading.RLock()
        self._embedders = dict(embedders or {})
        self.ids = np.load(self.dir / "ids.npy")
        self._vectors, self._indexes = {}, {}
        for model in MODELS:
            if (self.dir / f"{model}.npy").exists():
                ids, vec = load_embeddings(self.dir, model)
                if not np.array_equal(ids, self.ids):
                    raise ValueError(f"{model}.npy is not aligned with ids.npy")
                self._vectors[model] = vec
        if not self._vectors:
            raise FileNotFoundError(f"no <model>.npy found in {self.dir}")
        self.thresholds = self._load_thresholds()
        self._rebuild()

    # ---- helpers -------------------------------------------------------
    def _load_thresholds(self) -> dict:
        path = self.dir / "thresholds.json"
        data = json.loads(path.read_text()) if path.exists() else {}
        return {m: float(data.get(m, 0.0)) for m in MODELS}

    def _rebuild(self) -> None:
        self._indexes = {m: _ModelIndex(v) for m, v in self._vectors.items()}
        self._pos = {int(i): n for n, i in enumerate(self.ids)}

    def _embedder(self, model: str):
        if model not in self._embedders:
            self._embedders[model] = OnnxEmbedder(self.dir / f"{model}.onnx", model)
        return self._embedders[model]

    def available_models(self) -> list:
        return list(self._vectors)

    # ---- SearchEngine interface ---------------------------------------
    def search(self, image_bytes: bytes, top_k: int = 20, model: str = "mobilenet_v2",
               candidate_ids: Optional[list] = None) -> SearchOutput:
        if model not in MODELS:
            raise ValueError(f"unknown model: {model}")
        if model not in self._vectors:
            raise ValueError(f"model not available (no vectors): {model}")
        query = self._embedder(model).embed(image_bytes)  # ValueError if not an image
        threshold = self.thresholds[model]
        with self._lock:
            index = self._indexes[model]
            if candidate_ids is None:
                pos, scores = index.top_k(query, top_k)
            else:
                rows = np.array(sorted(self._pos[i] for i in set(candidate_ids) if i in self._pos),
                                dtype=np.int64)
                pos, scores = index.top_k_among(query, rows, top_k)
            ids = self.ids[pos]
        scores = np.clip(scores, 0.0, 1.0)  # contract: score in [0, 1]
        hits = [Hit(int(i), round(float(s), 4)) for i, s in zip(ids, scores)]
        no_relevant = not hits or hits[0].score < threshold
        return SearchOutput([] if no_relevant else hits, no_relevant, threshold, model)

    def add_or_update(self, product_id: int, image_bytes: bytes) -> None:
        """Compute the vector of a product with EVERY loaded model, then insert or replace it."""
        new = {m: self._embedder(m).embed(image_bytes) for m in self._vectors}  # may raise ValueError
        with self._lock:
            if product_id in self._pos:
                row = self._pos[product_id]
                for m, v in new.items():
                    self._vectors[m][row] = v
            else:
                self.ids = np.append(self.ids, np.int64(product_id))
                for m, v in new.items():
                    self._vectors[m] = np.vstack([self._vectors[m], v[None]]).astype(np.float32)
            self._rebuild()
            self._save()

    def remove(self, product_id: int) -> None:
        with self._lock:
            if product_id not in self._pos:
                return
            keep = self.ids != product_id
            self.ids = self.ids[keep]
            for m in self._vectors:
                self._vectors[m] = self._vectors[m][keep]
            self._rebuild()
            self._save()

    def size(self) -> int:
        return int(len(self.ids))

    def _save(self) -> None:
        """Write the files back (ids first removed so a changed id list is accepted)."""
        if not self.persist:
            return
        (self.dir / "ids.npy").unlink(missing_ok=True)
        for m, vec in self._vectors.items():
            save_embeddings(self.dir, self.ids, l2_normalize(vec), m)
