"""Calibrate the "no relevant result" threshold from the test queries (B4).

A query is accepted if its top-1 similarity is >= threshold. We maximise balanced accuracy
between in-catalog and out-of-catalog queries; leave-one-out gives a less optimistic estimate.

Run from the repo root:  python -m eval.calibrate_threshold
"""
import csv
import json
from pathlib import Path

from core import MODELS
from core.retrieval_engine import RetrievalEngine
from eval.run_eval import DATA

QUERIES = Path("docs/test_queries")
OUT = Path("eval/results/calibration.json")


def balanced_accuracy(samples: list, t: float) -> float:
    """samples = [(score, in_catalog)]."""
    pos = [s for s, y in samples if y]
    neg = [s for s, y in samples if not y]
    return (sum(s >= t for s in pos) / len(pos) + sum(s < t for s in neg) / len(neg)) / 2


def best_threshold(samples: list) -> float:
    """Midpoint between two neighbouring scores with the best balanced accuracy."""
    scores = sorted({s for s, _ in samples})
    cuts = [(a + b) / 2 for a, b in zip(scores, scores[1:])]
    return max(cuts, key=lambda t: balanced_accuracy(samples, t))


def leave_one_out(samples: list) -> float:
    """Balanced accuracy when each query is judged by a threshold fitted on the others."""
    ok = {True: [], False: []}
    for i, (score, label) in enumerate(samples):
        t = best_threshold(samples[:i] + samples[i + 1:])
        ok[label].append((score >= t) == label)
    return sum(sum(v) / len(v) for v in ok.values()) / 2


def load_queries() -> list:
    rows = []
    for half in ("A", "B"):
        with open(QUERIES / half / "manifest.csv", newline="", encoding="utf-8") as fh:
            rows += [(r["id"], r["category"], QUERIES / half / r["file"]) for r in csv.DictReader(fh)]
    return rows


def main():
    engine = RetrievalEngine(DATA / "embeddings", persist=False)
    engine.thresholds = {m: 0.0 for m in MODELS}
    queries = load_queries()
    result = {}
    for model in MODELS:
        scored = [(qid, cat, engine.search(path.read_bytes(), top_k=1, model=model).hits[0].score)
                  for qid, cat, path in queries]
        samples = [(score, cat != "other") for _, cat, score in scored]
        t = best_threshold(samples)
        result[model] = {
            "threshold": round(t, 4),
            "balanced_accuracy": round(balanced_accuracy(samples, t), 3),
            "leave_one_out": round(leave_one_out(samples), 3),
            "n_in": sum(y for _, y in samples),
            "n_out": sum(not y for _, y in samples),
            "scores": {qid: {"category": cat, "top1": score} for qid, cat, score in scored},
        }
        print(f"\n{model}: " + ", ".join(f"{k}={v}" for k, v in result[model].items() if k != "scores"))
        for qid, cat, score in sorted(scored, key=lambda x: x[2]):
            print(f"  {score:.3f}  {qid}  {cat}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()