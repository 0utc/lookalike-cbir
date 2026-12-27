"""A7: prepare my half of the test-query set (own phone photos).

Raw photos (outside the repo) are named <category_slug>-<n>-<phone|camera>.jpg, same rule as B7
(see scripts/b7_prepare_queries.py), for example  sofa-1-phone.jpg, wall_art-2-phone.jpg.
An object that belongs to NO catalog category (fan, scooter...) is named other-<object>-<n>-<phone|camera>.jpg,
for example  other-fan-1-phone.jpg. These "out-of-catalog" queries test the "no relevant result" rule and
look-alikes between categories; they are left out of the category-accuracy numbers.
Output: docs/test_queries/A/qA01.jpg ... (max 512 px, EXIF/GPS removed) + manifest.csv,
and the table inside docs/TEST_QUERIES.md is refreshed.

Run from the repo root:
  python scripts/a7_prepare_queries.py                 # prepare + report
  python scripts/a7_prepare_queries.py --try           # also show what the search engine returns
Raw folder: QUERY_RAW_DIR_A in .env/env (default ../query_raw_A).
"""
import argparse
import csv
import hashlib
import os
import re
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # lets `core` be imported when run as a script
from b2a_build_tiny import CATEGORIES
from b7_prepare_queries import parse_name

RAW = Path(os.environ.get("QUERY_RAW_DIR_A", "../query_raw_A"))
OUT = Path("docs/test_queries/A")
B_MANIFEST = Path("docs/test_queries/B/manifest.csv")
DOC = Path("docs/TEST_QUERIES.md")
MAX_SIDE = 512
OWN_SOURCES = {"phone", "camera"}  # my half = my own photos (the web photos belong to B7)
TARGET = 15
START, END = "<!-- A-TABLE-START -->", "<!-- A-TABLE-END -->"
OTHER = "other"
OTHER_RE = re.compile(r"other-(?P<label>[a-z0-9_]+)-(?P<n>\d+)-(?P<source>phone|camera|web)")


def parse_query_name(stem: str):
    """Return (category, object_label, source). category is a catalog slug or 'other'."""
    m = OTHER_RE.fullmatch(stem)
    if m:
        return OTHER, m["label"], m["source"]
    slug, _, source = parse_name(stem)
    return slug, "", source


def taken_on(img: Image.Image) -> str:
    """Date (YYYY-MM-DD) from EXIF if present, else ''. Only the date is kept, never the place."""
    try:
        raw = img.getexif().get_ifd(0x8769).get(0x9003) or img.getexif().get(0x0132)
        return datetime.strptime(str(raw), "%Y:%m:%d %H:%M:%S").strftime("%Y-%m-%d")
    except (ValueError, TypeError, KeyError, AttributeError):
        return ""


def prepare(raw_dir: Path, out_dir: Path) -> list:
    """Validate names, drop EXIF, resize, save as qA01.jpg...; return the manifest rows."""
    files = sorted(p for p in raw_dir.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
    if not files:
        raise SystemExit(f"No photos found in {raw_dir.resolve()}")
    seen, rows = {}, []
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("qA*.jpg"):
        old.unlink()  # rebuild from scratch so the folder always matches the manifest
    for p in files:
        slug, label, source = parse_query_name(p.stem)
        if source not in OWN_SOURCES:
            raise ValueError(f"{p.name}: source must be phone or camera (web photos belong to B7)")
        digest = hashlib.sha1(p.read_bytes()).hexdigest()
        if digest in seen:
            raise ValueError(f"{p.name} is an exact duplicate of {seen[digest]}")
        seen[digest] = p.name
        with Image.open(p) as im:
            date = taken_on(im)
            im = ImageOps.exif_transpose(im).convert("RGB")  # apply rotation, drop EXIF
            im.thumbnail((MAX_SIDE, MAX_SIDE))
            idx = len(rows) + 1
            name = f"qA{idx:02d}.jpg"
            im.save(out_dir / name, "JPEG", quality=85)
            rows.append({"id": f"qA{idx:02d}", "file": name, "category": slug, "source": source,
                         "original_name": p.name, "width": im.width, "height": im.height, "taken_on": date,
                         "object": label})
    with open(out_dir / "manifest.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return rows


def read_manifest(path: Path) -> list:
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def coverage(rows_a: list, rows_b: list) -> dict:
    """Counts per category for A, B and both, plus the categories nobody covers."""
    a = Counter(r["category"] for r in rows_a if r["category"] != OTHER)
    b = Counter(r["category"] for r in rows_b if r["category"] != OTHER)
    both = a + b
    return {"A": a, "B": b, "both": both, "missing": [c for c in CATEGORIES if both[c] == 0]}


def render_table(rows: list) -> str:
    lines = ["| id | category | object | source | taken on | original name |",
             "|----|----------|--------|--------|----------|---------------|"]
    lines += [f"| {r['id']} | {r['category']} | {r.get('object') or '-'} | {r['source']} | "
              f"{r['taken_on'] or '-'} | {r['original_name']} |" for r in rows]
    return "\n".join(lines)


def update_doc(rows: list, doc: Path = DOC) -> bool:
    """Replace the generated table between the markers; return False if the markers are missing."""
    text = doc.read_text(encoding="utf-8")
    if START not in text or END not in text:
        return False
    head, rest = text.split(START, 1)
    tail = rest.split(END, 1)[1]
    doc.write_text(f"{head}{START}\n{render_table(rows)}\n{END}{tail}", encoding="utf-8")
    return True


def report(rows: list, rows_b: list) -> None:
    cov = coverage(rows, rows_b)
    n_other = sum(r["category"] == OTHER for r in rows)
    print(f"\n{len(rows)} queries ({len(rows) - n_other} in a catalog category, {n_other} out-of-catalog) -> {OUT}  ({sum((OUT / r['file']).stat().st_size for r in rows) / 1e6:.2f} MB)")
    print("A per category:", dict(cov["A"]))
    print("A per source:  ", dict(Counter(r["source"] for r in rows)))
    if rows_b:
        print("A + B per category:", dict(cov["both"]))
    print("Categories with NO test query (A + B):", cov["missing"] or "none")
    n_cat = len(cov["A"])
    if len(rows) < TARGET:
        print(f"WARNING: {len(rows)} photos, target is about {TARGET}.")
    if n_cat < 6:
        print(f"WARNING: only {n_cat} catalog categories in A, aim for at least 6 (add table, lamp, rug, ...).")
    if not any(r["source"] == "phone" for r in rows):
        print("WARNING: no photo marked 'phone' (the assignment asks for phone photos).")


def try_engine(rows: list, rows_b: list) -> None:
    """Optional first look: what does the real engine return for each query?"""
    from core.retrieval_engine import RetrievalEngine

    db = Path(os.environ.get("DB_PATH", "data/catalog_full.db"))
    con = sqlite3.connect(db)
    info = {i: (n, c) for i, n, c in con.execute(
        "SELECT p.id, p.name, c.slug FROM products p JOIN categories c ON c.id = p.category_id")}
    con.close()
    engine = RetrievalEngine(os.environ.get("EMBEDDINGS_DIR", "data/embeddings"), persist=False)
    for model in engine.available_models():
        ok, n_in = 0, 0
        scores = {"in-catalog": [], "out-of-catalog": []}
        print(f"\n=== {model} ===")
        for r in rows:
            out = engine.search((OUT / r["file"]).read_bytes(), top_k=3, model=model)
            top = [(info[h.id], h.score) for h in out.hits]
            names = " ; ".join(f"{n[:26]} ({sc:.2f})" for (n, _), sc in top)
            if r["category"] == OTHER:
                scores["out-of-catalog"].append(top[0][1])
                label = f"other:{r['object']}"
                print(f"{r['id']} {label:<22} top-1: {top[0][0][1]:<11}       | {names}")
                continue
            match = top[0][0][1] == r["category"]
            ok += match
            n_in += 1
            scores["in-catalog"].append(top[0][1])
            print(f"{r['id']} {r['category']:<22} top-1: {top[0][0][1]:<11} {'OK  ' if match else 'MISS'} | {names}")
        if n_in:
            print(f"top-1 in the right category: {ok}/{n_in}  (out-of-catalog queries not counted)")
        for kind, vals in scores.items():
            if vals:
                print(f"top-1 similarity, {kind}: mean {sum(vals) / len(vals):.2f}, "
                      f"min {min(vals):.2f}, max {max(vals):.2f}  ({len(vals)} queries)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--try", dest="try_engine", action="store_true", help="show the engine's answers")
    args = ap.parse_args()
    rows = prepare(RAW, OUT)
    rows_b = read_manifest(B_MANIFEST)
    report(rows, rows_b)
    print("docs/TEST_QUERIES.md table updated." if update_doc(rows) else "TEST_QUERIES.md markers not found.")
    if args.try_engine:
        try_engine(rows, rows_b)


if __name__ == "__main__":
    main()
