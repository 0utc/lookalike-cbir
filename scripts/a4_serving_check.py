"""A4: CPU serving check - RAM and latency of the real engine, written to docs/SERVING_CHECK.md.

Run on the machine that stands for the target (4 GB RAM, CPU only), with the catalog and the
embeddings from A2 in place:
  python scripts/a4_serving_check.py --db data/catalog_full.db --images data/images_full \
      --embeddings data/embeddings --n 50

Queries are the EXTRA views of random products (images the catalog vectors were not computed from),
read as raw bytes exactly like an uploaded file. Time = whole search(): decode, preprocess,
ONNX inference, ranking.
"""
import argparse
import platform
import random
import sqlite3
import statistics
import sys
import time
from pathlib import Path

import psutil

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.retrieval_engine import RetrievalEngine  # noqa: E402

RAM_LIMIT_MB = 1500   # decision rule: leaves room for the OS, the API and the browser on 4 GB
P95_LIMIT_S = 1.0


def rss_mb() -> float:
    return psutil.Process().memory_info().rss / 1e6


def pick_queries(db: Path, images: Path, n: int):
    con = sqlite3.connect(db)
    paths = [r[0] for r in con.execute("SELECT image_path FROM product_images")]
    con.close()
    random.Random(0).shuffle(paths)
    return [(images / p).read_bytes() for p in paths[:n]]


def percentile(values, q):
    values = sorted(values)
    return values[min(len(values) - 1, int(round(q * (len(values) - 1))))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--images", required=True)
    ap.add_argument("--embeddings", required=True)
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--out", default="docs/SERVING_CHECK.md")
    args = ap.parse_args()

    queries = pick_queries(Path(args.db), Path(args.images), args.n)
    base = rss_mb()
    t0 = time.perf_counter()
    engine = RetrievalEngine(args.embeddings, persist=False)
    load_s = time.perf_counter() - t0
    rows, peak = [], base
    for model in engine.available_models():
        engine.search(queries[0], top_k=10, model=model)  # first call loads the ONNX session
        after_first = rss_mb()
        times = []
        for q in queries:
            t = time.perf_counter()
            engine.search(q, top_k=20, model=model)
            times.append(time.perf_counter() - t)
        peak = max(peak, rss_mb())
        rows.append((model, after_first, statistics.median(times), percentile(times, 0.95), max(times)))
        print(f"{model}: p50={rows[-1][2] * 1000:.0f} ms  p95={rows[-1][3] * 1000:.0f} ms")

    ok = peak < RAM_LIMIT_MB and all(r[3] < P95_LIMIT_S for r in rows)
    ram_gb = psutil.virtual_memory().total / 1e9
    lines = [
        "# CPU serving check (A4)", "",
        f"Machine: {platform.system()} {platform.machine()}, {psutil.cpu_count(logical=True)} logical CPUs, "
        f"{ram_gb:.1f} GB RAM. Python {platform.python_version()}.",
        f"Catalog: {engine.size()} products. Queries: {len(queries)} extra-view images per model. "
        "Backend runs ONNX Runtime (CPU), no PyTorch.", "",
        f"Engine load (vectors + index): {load_s:.2f} s. Process RAM before loading: {base:.0f} MB.", "",
        "| Model | RAM after first query (MB) | p50 (ms) | p95 (ms) | max (ms) |",
        "|-------|---------------------------|----------|----------|----------|",
    ]
    lines += [f"| {m} | {r:.0f} | {p50 * 1000:.0f} | {p95 * 1000:.0f} | {mx * 1000:.0f} |"
              for m, r, p50, p95, mx in rows]
    lines += ["", f"Peak RAM of the process: {peak:.0f} MB.", "",
              "## Decision",
              (f"Peak RAM < {RAM_LIMIT_MB} MB and p95 < {P95_LIMIT_S:.0f} s on this machine: "
               "ONNX Runtime FP32 is kept; no quantisation needed."
               if ok else
               f"Limits exceeded (RAM {RAM_LIMIT_MB} MB, p95 {P95_LIMIT_S:.0f} s): "
               "serve only one model at a time and/or quantise to int8 (SCOPE S7).")]
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"written {args.out}")


if __name__ == "__main__":
    main()
