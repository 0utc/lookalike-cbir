"""Failure analysis (B4): wrong categories on real photos and in the catalog.

Run from the repo root:  python -m eval.failure_analysis
"""
import json
import random
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from core import MODELS
from core.retrieval_engine import RetrievalEngine
from eval.calibrate_threshold import load_queries
from eval.run_eval import DATA, SEED, find_twins, load_catalog

FIGURES = Path("docs/figures")
OUT = Path("eval/results/failures.json")
CELL = 200


def draw_rows(rows: list, path: Path) -> None:
    """rows = [[(image_path, label), ...]]: first cell is the query, then its results."""
    sheet = Image.new("RGB", (CELL * 4, (CELL + 20) * len(rows)), "white")
    draw = ImageDraw.Draw(sheet)
    for y, row in enumerate(rows):
        for x, (src, label) in enumerate(row):
            with Image.open(src) as im:
                thumb = ImageOps.contain(im.convert("RGB"), (CELL - 8, CELL - 8))
            sheet.paste(thumb, (x * CELL + 4, y * (CELL + 20) + 4))
            draw.text((x * CELL + 4, y * (CELL + 20) + CELL), label, fill="black")
    sheet.save(path, quality=85)


def main():
    cat_of, main_img, _ = load_catalog(DATA / "catalog_full.db")
    twins = find_twins(main_img)
    images = DATA / "images_full"
    engine = RetrievalEngine(DATA / "embeddings", persist=False)
    engine.thresholds = {m: 0.0 for m in MODELS}
    ids = sorted(cat_of)
    sample = random.Random(SEED).sample(ids, 600)
    FIGURES.mkdir(parents=True, exist_ok=True)
    result = {}

    for model in MODELS:
        ok, total, rows = Counter(), Counter(), []
        for qid, category, path in load_queries():
            if category == "other":
                continue
            hits = engine.search(path.read_bytes(), top_k=3, model=model).hits
            half = qid[1]  # 'A' or 'B'
            total[half] += 1
            if cat_of[hits[0].id] == category:
                ok[half] += 1
            elif half == "A":
                rows.append([(path, f"{qid} {category}")] +
                            [(images / main_img[h.id], f"{cat_of[h.id]} {h.score:.2f}") for h in hits])

        pairs = Counter()
        for qid in sample:
            out = engine.search((images / main_img[qid]).read_bytes(), top_k=1, model=model,
                                candidate_ids=[i for i in ids if i not in twins[qid]])
            found = cat_of[out.hits[0].id]
            if found != cat_of[qid]:
                pairs[f"{cat_of[qid]} -> {found}"] += 1

        result[model] = {
            "real_photos_top1": {h: f"{ok[h]}/{total[h]}" for h in sorted(total)},
            "catalog_confusions": dict(pairs.most_common(8)),
        }
        print(model, json.dumps(result[model], indent=2))
        if rows:
            draw_rows(rows, FIGURES / f"failures_{model}.jpg")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()