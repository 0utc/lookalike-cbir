"""Choose the search engine used by the API."""
import logging
from pathlib import Path
from typing import Optional

from core import StubEngine
from core.retrieval_engine import RetrievalEngine

log = logging.getLogger("uvicorn.error")


def build_engine(embeddings_dir: Optional[Path], catalog_ids: list):
    """Real engine if vectors exist, otherwise the stub (with a warning).

    Raises RuntimeError if the vectors do not belong to the current catalog.
    """
    if embeddings_dir is None or not (Path(embeddings_dir) / "ids.npy").exists():
        log.warning("No embeddings found: using the STUB engine (random results).")
        return StubEngine(ids=catalog_ids)
    engine = RetrievalEngine(embeddings_dir)
    if set(engine.ids.tolist()) != set(catalog_ids):
        raise RuntimeError(f"Embeddings ({engine.size()} ids) do not match the catalog "
                           f"({len(catalog_ids)} products): check DB_PATH and EMBEDDINGS_DIR.")
    return engine