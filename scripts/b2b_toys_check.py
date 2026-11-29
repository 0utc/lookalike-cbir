"""B2b step 1: where do toys (and enough products overall) exist in ABO?

Reads data/interim/listings_index.jsonl.gz (built by b2a_explore.py), no downloads.
Run from the repo root:  python scripts/b2b_toys_check.py
"""
import gzip
import json
import os
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(os.environ.get("DATA_DIR", "data"))
INDEX = DATA / "interim" / "listings_index.jsonl.gz"
TOY_WORDS = ("TOY", "GAME", "PUZZLE", "DOLL")

total = Counter()
usable = Counter()                   # >= 2 images and an English name
toy_types = defaultdict(Counter)     # domain -> toy-like product_type -> count

with gzip.open(INDEX, "rt", encoding="utf-8") as fh:
    for line in fh:
        r = json.loads(line)
        d = r["domain"]
        total[d] += 1
        usable[d] += r["n_images"] >= 2 and bool(r["name_en"])
        if r["ptype"] and any(w in r["ptype"] for w in TOY_WORDS):
            toy_types[d][r["ptype"]] += 1

print("domain: total / usable / toy-like")
for d, n in total.most_common():
    print(f"  {d}: {n} / {usable[d]} / {sum(toy_types[d].values())}")
print("\nToy-like product types per marketplace (top 5):")
for d, c in sorted(toy_types.items(), key=lambda kv: -sum(kv[1].values())):
    print(f"  {d}: {dict(c.most_common(5))}")