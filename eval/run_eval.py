"""Evaluate a SearchEngine on the catalog (B4).

Task 1 (category): query = a catalog image, relevant = other products of the same category -> P@K.
Task 2 (same product): query = an extra view of a product, relevant = that product -> Recall@K, MRR@10.
Products sharing the same main image (size variants) count as one item.

Run from the repo root:
    python -m eval.run_eval --engine real --n 600
"""
import argparse
import json
import os
import random
import sqlite3
from collections import defaultdict
from pathlib import Path
from statistics import mean

from core import MODELS, StubEngine
from core.retrieval_engine import RetrievalEngine
from eval.metrics import hit_at_k, precision_at_k, reciprocal_rank

KS = (1, 5, 10)
SEED = 42
DATA = Path(os.environ.get("DATA_DIR", "data"))


def make_engine(name: str, ids: list, embeddings_dir: Path):
    """Engine factory. The threshold is disabled: we evaluate the raw ranking."""
    if name == "stub":
        return StubEngine(ids=ids, threshold=0.0)
    engine = RetrievalEngine(embeddings_dir, persist=False)
    if set(engine.ids.tolist()) != set(ids):
        raise SystemExit("Embeddings do not match the catalog.")
    engine.thresholds = {m: 0.0 for m in MODELS}
    return engine


def load_catalog(db_path: Path):
    con = sqlite3.connect(db_path)
    cat_of = dict(con.execute("SELECT p.id, c.slug FROM products p JOIN categories c ON c.id = p.category_id"))
    main_img = dict(con.execute("SELECT id, image_path FROM products"))
    extras = defaultdict(list)
    for pid, path in con.execute("SELECT product_id, image_path FROM product_images ORDER BY id"):
        extras[pid].append(path)
    con.close()
    return cat_of, main_img, extras


def find_twins(main_img: dict) -> dict:
    """{id: ids of all products with the same main image, itself included}."""
    by_image = defaultdict(set)
    for pid, path in main_img.items():
        by_image[path].add(pid)
    return {pid: by_image[path] for pid, path in main_img.items()}


def category_task(engine, model, qids, cat_of, main_img, twins, images_dir):
    """P@K and per-category P@10, query = main image (itself and its twins excluded)."""
    ids = sorted(cat_of)
    by_cat = defaultdict(set)
    for pid, c in cat_of.items():
        by_cat[c].add(pid)
    scores = {k: [] for k in KS}
    per_cat = defaultdict(list)
    for qid in qids:
        data = (images_dir / main_img[qid]).read_bytes()
        out = engine.search(data, top_k=max(KS), model=model,
                            candidate_ids=[i for i in ids if i not in twins[qid]])
        ranked = [h.id for h in out.hits]
        relevant = by_cat[cat_of[qid]] - twins[qid]
        for k in KS:
            scores[k].append(precision_at_k(ranked, relevant, k))
        per_cat[cat_of[qid]].append(precision_at_k(ranked, relevant, 10))
    return ({f"P@{k}": mean(v) for k, v in scores.items()},
            {c: mean(v) for c, v in sorted(per_cat.items())})


def same_product_task(engine, model, qids, extras, twins, images_dir, rng):
    """Recall@K and MRR@10, query = one extra view of each sampled product."""
    hits = {k: [] for k in KS}
    rr = []
    for qid in qids:
        data = (images_dir / rng.choice(extras[qid])).read_bytes()
        out = engine.search(data, top_k=max(KS), model=model)
        ranked = [qid if h.id in twins[qid] else h.id for h in out.hits]
        for k in KS:
            hits[k].append(hit_at_k(ranked, qid, k))
        rr.append(reciprocal_rank(ranked, qid))
    return {**{f"R@{k}": mean(v) for k, v in hits.items()}, "MRR@10": mean(rr)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", type=Path, default=DATA / "catalog_full.db")
    ap.add_argument("--images", type=Path, default=DATA / "images_full")
    ap.add_argument("--embeddings", type=Path, default=DATA / "embeddings")
    ap.add_argument("--engine", default="real", choices=["real", "stub"])
    ap.add_argument("--models", nargs="+", default=list(MODELS), choices=MODELS)
    ap.add_argument("--n", type=int, default=600, help="queries per task")
    args = ap.parse_args()

    cat_of, main_img, extras = load_catalog(args.db)
    twins = find_twins(main_img)
    engine = make_engine(args.engine, sorted(cat_of), args.embeddings)
    qids = random.Random(SEED).sample(sorted(cat_of), min(args.n, len(cat_of)))
    result = {"engine": args.engine, "db": args.db.name, "n_queries": len(qids), "seed": SEED, "models": {}}

    for model in args.models:
        print(f"Evaluating {model}...", flush=True)
        p, per_cat = category_task(engine, model, qids, cat_of, main_img, twins, args.images)
        r = same_product_task(engine, model, qids, extras, twins, args.images, random.Random(SEED))
        result["models"][model] = {"category": p, "per_category_P@10": per_cat, "same_product": r}

    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / f"{args.engine}_{args.db.stem}.json"
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(f"\nEngine={args.engine} db={args.db.name} queries={len(qids)} seed={SEED}\n")
    print("| Model | " + " | ".join(f"P@{k}" for k in KS) + " | " +
          " | ".join(f"R@{k}" for k in KS) + " | MRR@10 |")
    print("|---|" + "---|" * (2 * len(KS) + 1))
    for m, v in result["models"].items():
        row = [v["category"][f"P@{k}"] for k in KS] + [v["same_product"][f"R@{k}"] for k in KS]
        print(f"| {m} | " + " | ".join(f"{x:.3f}" for x in row) + f" | {v['same_product']['MRR@10']:.3f} |")
    print("\nSaved:", out)


if __name__ == "__main__":
    main()