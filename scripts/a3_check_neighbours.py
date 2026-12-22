"""A3 final check: do the real vectors give sensible neighbours?

Query = an EXTRA view of a product (not the image its catalog vector came from).
For each model we report (a) how often the top-1 result is in the same category and
(b) how often the same product is found in the top 10.
With 12 balanced categories a random engine scores about 8% on (a), so a good engine
is far above that. A very low score usually means misaligned ids or a preprocessing bug.

Run:  python scripts/a3_check_neighbours.py --db data/catalog_full.db --images data/images_full \
          --embeddings data/embeddings --n 60
"""
import argparse
import random
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.retrieval_engine import RetrievalEngine  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--images", required=True)
    ap.add_argument("--embeddings", required=True)
    ap.add_argument("--n", type=int, default=60)
    args = ap.parse_args()

    con = sqlite3.connect(args.db)
    cat = dict(con.execute("SELECT id, category_id FROM products"))
    name = dict(con.execute("SELECT id, name FROM products"))
    rows = con.execute("SELECT product_id, image_path FROM product_images").fetchall()
    con.close()
    random.Random(0).shuffle(rows)
    rows = rows[: args.n]

    engine = RetrievalEngine(args.embeddings, persist=False)
    for model in engine.available_models():
        same_cat = same_prod = 0
        for k, (pid, path) in enumerate(rows):
            out = engine.search((Path(args.images) / path).read_bytes(), top_k=10, model=model)
            ids = [h.id for h in out.hits]
            same_cat += bool(ids) and cat[ids[0]] == cat[pid]
            same_prod += pid in ids
            if k < 5:
                print(f"[{model}] query of '{name[pid][:40]}' -> top-1 '{name[ids[0]][:40]}' "
                      f"({'same' if cat[ids[0]] == cat[pid] else 'different'} category)")
        n = len(rows)
        print(f"[{model}] top-1 same category: {same_cat / n:.0%}   same product in top 10: {same_prod / n:.0%}\n")


if __name__ == "__main__":
    main()
