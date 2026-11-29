"""B2b: build the full catalog (capped balanced sample, SQLite + thumbnails).

Reuses the B2a pipeline. Writes data/catalog_full.db and data/images_full/
(separate from the tiny catalog). Prices and stock are SIMULATED (seeded).

Run from the repo root:  python scripts/b2b_build_full.py
"""
import os
import random
from pathlib import Path

# Must be set BEFORE importing b2a_build_tiny (it reads them at import time).
_data = Path(os.environ.get("DATA_DIR", "data"))
os.environ["DB_PATH"] = str(_data / "catalog_full.db")
os.environ["IMAGES_DIR"] = str(_data / "images_full")

import b2a_build_tiny as b  # noqa: E402

CAP = 800  # max products per category; smaller categories are taken whole


def sample_full(cands, paths):
    """Seeded sample: up to CAP usable products per category."""
    rng = random.Random(b.SEED)
    chosen = {}
    for slug in b.CATEGORIES:
        pool = sorted((r for r in cands[slug] if b.pick_images(r, paths)),
                      key=lambda r: r["item_id"])
        rng.shuffle(pool)
        for r in pool[:CAP]:
            r["slug"] = slug
            r["main_path"], r["extra_paths"] = b.pick_images(r, paths)
            chosen[r["item_id"]] = r
    return chosen


if __name__ == "__main__":
    cands = b.load_candidates()
    ids = {i for lst in cands.values() for r in lst for i in [r["main"], *r["others"]]}
    paths = b.load_image_paths(ids)
    print(f"Candidates: {sum(map(len, cands.values()))}, image paths resolved: {len(paths)}")
    chosen = sample_full(cands, paths)
    print("Selected:", len(chosen))
    b.fetch_descriptions(chosen)
    b.extract_images(chosen)
    b.fill_db(chosen)
    print("DB:", b.DB_PATH)