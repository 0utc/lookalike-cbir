"""B7: prepare my half of the test-query set.

Raw photos (outside the repo) are named <category_slug>-<n>-<source>.jpg, source in phone|camera|web.
Output: docs/test_queries/B/qB01.jpg ... (max 512 px, EXIF stripped) + manifest.csv.

Run from the repo root:  python scripts/b7_prepare_queries.py
Raw folder: QUERY_RAW_DIR in .env/env (default ../query_raw).
"""
import csv
import os
import re
from collections import Counter
from pathlib import Path

from PIL import Image, ImageOps

from b2a_build_tiny import CATEGORIES

RAW = Path(os.environ.get("QUERY_RAW_DIR", "../query_raw"))
OUT = Path("docs/test_queries/B")
MAX_SIDE = 512
PATTERN = re.compile(r"^([a-z_]+)-(\d+)-(phone|camera|web)$")


def parse_name(stem: str):
    """'wall_art-1-phone' -> ('wall_art', 1, 'phone'); raises ValueError if the name is invalid."""
    m = PATTERN.match(stem)
    if not m or m.group(1) not in CATEGORIES:
        raise ValueError(f"Bad file name '{stem}': expected <category>-<n>-<phone|camera|web>")
    return m.group(1), int(m.group(2)), m.group(3)


def main():
    files = sorted(p for p in RAW.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
    if not files:
        raise SystemExit(f"No photos found in {RAW.resolve()}")
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for idx, p in enumerate(files, start=1):
        slug, n, source = parse_name(p.stem)
        with Image.open(p) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")  # apply rotation, drop EXIF
            im.thumbnail((MAX_SIDE, MAX_SIDE))
            name = f"qB{idx:02d}.jpg"
            im.save(OUT / name, "JPEG", quality=85)
            rows.append({"id": f"qB{idx:02d}", "file": name, "category": slug, "source": source,
                         "original_name": p.name, "width": im.width, "height": im.height})
    with open(OUT / "manifest.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    total = sum((OUT / r["file"]).stat().st_size for r in rows)
    print(f"{len(rows)} queries -> {OUT}  ({total / 1e6:.2f} MB)")
    print("Per category:", dict(Counter(r["category"] for r in rows)))
    print("Per source:", dict(Counter(r["source"] for r in rows)))


if __name__ == "__main__":
    main()