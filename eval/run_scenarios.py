"""B6: run the API test scenarios against a RUNNING server with the real engine.

    Terminal 1:  uvicorn api.main:create_app --factory
    Terminal 2:  python -m eval.run_scenarios

Prints a result table and saves it to eval/results/api_scenarios.json.
"""
import json
from io import BytesIO
from pathlib import Path

import httpx
from PIL import Image

from core import MODELS

BASE = "http://127.0.0.1:8000"
OUT = Path("eval/results/api_scenarios.json")
NO_RESULT_PHOTO = Path("docs/test_queries/A/qA13.jpg")  # a watch: not in the catalog
results = []


def check(sid: str, scenario: str, passed: bool, actual: str) -> None:
    results.append({"id": sid, "scenario": scenario, "actual": actual, "pass": bool(passed)})


def search(c, data: bytes, **form) -> httpx.Response:
    return c.post("/api/v1/search/image", files={"image": ("q.jpg", data)}, data=form)


def convert(data: bytes, fmt: str) -> bytes:
    buf = BytesIO()
    Image.open(BytesIO(data)).convert("RGB").save(buf, fmt)
    return buf.getvalue()


def home(c) -> None:
    a = c.get("/api/v1/products/suggestions", params={"limit": 24}).json()
    b = c.get("/api/v1/products/suggestions", params={"limit": 24}).json()
    n = len({p["category"]["slug"] for p in a})
    check("H1", "Suggestions cover several categories", len(a) == 24 and n >= 6,
          f"{len(a)} products, {n} categories")
    check("H2", "Suggestions change between visits", [p["id"] for p in a] != [p["id"] for p in b],
          "two calls compared")


def images(c) -> None:
    """Formats, then relevance and ranking with one catalog image per category."""
    samples = {}
    for cat in c.get("/api/v1/categories").json():
        item = c.get("/api/v1/products", params={"category": cat["slug"], "page_size": 1}).json()["items"][0]
        samples[cat["slug"]] = c.get(item["image_url"]).content
    first = next(iter(samples.values()))
    for i, fmt in enumerate(("JPEG", "PNG", "WEBP"), start=1):
        r = search(c, convert(first, fmt))
        n = len(r.json().get("results", []))
        check(f"V{i}", f"Valid {fmt} accepted", r.status_code == 200 and n > 0,
              f"HTTP {r.status_code}, {n} results")
    for i, model in enumerate(MODELS, start=1):
        good, ordered = [], True
        for slug, data in samples.items():
            res = search(c, data, model=model, top_k=5).json()["results"]
            scores = [x["score"] for x in res]
            ordered &= bool(res) and scores == sorted(scores, reverse=True)
            if sum(x["product"]["category"]["slug"] == slug for x in res) >= 3:
                good.append(slug)
        missed = sorted(set(samples) - set(good))
        check(f"R{i}", f"Relevance across categories ({model}): 3 of top 5 in the query category",
              not missed, f"{len(good)}/{len(samples)} categories" + (f", missed: {', '.join(missed)}" if missed else ""))
        check(f"K{i}", f"Ranking sorted by score ({model})", ordered, f"{len(samples)} queries checked")


def rejections(c) -> None:
    cases = [("E1", "Text file rejected", b"hello", 415),
             ("E2", "File over 5 MB rejected", b"\xff\xd8\xff" + bytes(5 * 1024 * 1024), 413),
             ("E3", "Corrupt JPEG rejected", b"\xff\xd8\xff" + b"garbage" * 20, 422),
             ("E4", "Empty file rejected", b"", 422)]
    for sid, name, data, status in cases:
        r = search(c, data)
        check(sid, name, r.status_code == status, f"HTTP {r.status_code}: {r.json()['error']['code']}")


def text_and_no_result(c) -> None:
    r = c.get("/api/v1/search/text", params={"q": "chair"}).json()
    check("T1", "Text search alone returns results", r["total"] > 0, f"{r['total']} results")
    r = c.get("/api/v1/search/text", params={"q": "zzzzqqq"}).json()
    check("T2", "Unknown word gives 'no relevant result'", r["no_relevant_result"], f"{r['total']} results")
    r = search(c, NO_RESULT_PHOTO.read_bytes()).json()
    check("T3", "Out-of-catalog photo (watch) gives 'no relevant result'", r["no_relevant_result"],
          f"{r['total']} results, threshold {r['threshold']}")


def main():
    with httpx.Client(base_url=BASE, timeout=60) as c:
        for group in (home, images, rejections, text_and_no_result):
            group(c)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("| ID | Scenario | Actual | Result |\n|---|---|---|---|")
    for r in results:
        print(f"| {r['id']} | {r['scenario']} | {r['actual']} | {'PASS' if r['pass'] else 'FAIL'} |")


if __name__ == "__main__":
    main()
