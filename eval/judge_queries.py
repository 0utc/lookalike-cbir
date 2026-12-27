"""Human relevance judgements of the test queries (B7).

The top-K results of both models are pooled per query and shown shuffled, without model
names or scores, so the judge cannot favour a model. Out-of-catalog queries ("other") are
skipped: nothing in the catalog can be relevant for them.

Run from the repo root:
    python -m eval.judge_queries            # judge in the browser (http://127.0.0.1:8008)
    python -m eval.judge_queries --report   # Precision@K from the saved judgements
"""
import argparse
import csv
import html
import json
import random
import sqlite3
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from statistics import mean

from core import MODELS
from core.retrieval_engine import RetrievalEngine
from eval.calibrate_threshold import load_queries
from eval.metrics import precision_at_k
from eval.run_eval import DATA

K = 5
PORT = 8008
JUDGEMENTS = Path("eval/judgements.csv")
RANKINGS = Path("eval/results/judge_rankings.json")
SUMMARY = Path("eval/results/judgements_summary.json")


def build_pool(qid: str, rankings: dict, image_of: dict) -> list:
    """Cards to judge: one per distinct image, as [(image_path, [product ids])], shuffled."""
    cards = {}
    for ranked in rankings.values():
        for pid in ranked:
            ids = cards.setdefault(image_of[pid], [])
            if pid not in ids:
                ids.append(pid)
    pool = sorted(cards.items())
    random.Random(qid).shuffle(pool)
    return pool


def load_judgements(path: Path = JUDGEMENTS) -> dict:
    """{query id: {product id: True/False}}."""
    out = {}
    if path.exists():
        with open(path, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                out.setdefault(r["query_id"], {})[int(r["product_id"])] = r["relevant"] == "1"
    return out


def save_judgements(judged: dict, path: Path = JUDGEMENTS) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["query_id", "product_id", "relevant"])
        for qid in sorted(judged):
            w.writerows([qid, pid, int(rel)] for pid, rel in sorted(judged[qid].items()))


def is_judged(qid: str, per_model: dict, judged: dict) -> bool:
    return all(pid in judged.get(qid, {}) for ranked in per_model.values() for pid in ranked)


def summarise(rankings: dict, judged: dict, k: int) -> dict:
    """P@1, P@k and share of queries with a relevant result in the top k, per model and half."""
    done = [q for q in rankings if is_judged(q, rankings[q], judged)]
    result = {"k": k, "judged": len(done), "queries": len(rankings), "models": {}}
    for model in MODELS:
        result["models"][model] = {}
        for half in ("A", "B", "all"):
            qids = [q for q in done if half == "all" or q[1] == half]  # ids are qA01, qB01
            if not qids:
                continue
            rel = {q: {p for p, r in judged[q].items() if r} for q in qids}
            result["models"][model][half] = {
                "n": len(qids),
                "P@1": mean(precision_at_k(rankings[q][model], rel[q], 1) for q in qids),
                f"P@{k}": mean(precision_at_k(rankings[q][model], rel[q], k) for q in qids),
                f"success@{k}": mean(float(any(p in rel[q] for p in rankings[q][model])) for q in qids),
            }
    return result


def compute_rankings(queries: list, k: int) -> dict:
    """{query id: {model: [product ids]}}, with the threshold disabled."""
    engine = RetrievalEngine(DATA / "embeddings", persist=False)
    engine.thresholds = {m: 0.0 for m in MODELS}
    rankings = {}
    for qid, _, path in queries:
        data = path.read_bytes()
        rankings[qid] = {m: [h.id for h in engine.search(data, top_k=k, model=m).hits] for m in MODELS}
    return rankings


PAGE = """<!doctype html><meta charset="utf-8"><title>Relevance judgements</title><style>
body{{font:14px system-ui;margin:20px}} section{{border-top:2px solid #999;padding:12px 0}}
.row{{display:flex;flex-wrap:wrap;gap:8px;align-items:flex-start}}
img{{width:170px;height:170px;object-fit:contain;background:#fff}}
label{{width:178px;border:4px solid #ddd;cursor:pointer;font-size:12px}}
label:has(:checked){{border-color:#1a7f37;background:#e6f4ea}} .q{{border:4px solid #000;margin-right:20px}}
button{{margin-top:8px;padding:6px 14px}}</style>
<p><b>Relevant</b> = same kind of object AND visibly similar (shape, colour or style).
Tick the relevant ones, then save the query. Unticked = not relevant.</p>{body}
<script>
async function save(qid, button) {{
  const boxes = button.parentElement.querySelectorAll("input:checked");
  const res = await fetch("/save", {{method: "POST",
    body: JSON.stringify({{qid, cards: [...boxes].map(b => +b.value)}})}});
  button.textContent = res.ok ? "Saved ✓" : "Error, see the terminal";
}}
</script>"""


def render(queries: list, pools: dict, names: dict, judged: dict) -> str:
    sections = []
    for qid, category, _ in queries:
        saved = judged.get(qid, {})
        cards = "".join(
            f'<label><img loading="lazy" src="/p/{qid}/{i}"><br>'
            f'<input type="checkbox" value="{i}"{" checked" if saved.get(ids[0]) else ""}> '
            f"{html.escape(names[ids[0]][:70])}</label>"
            for i, (_, ids) in enumerate(pools[qid]))
        done = all(p in saved for _, ids in pools[qid] for p in ids)
        sections.append(
            f'<section><h3>{qid} ({category})</h3><div class="row">'
            f'<img class="q" src="/q/{qid}">{cards}</div>'
            f'<button onclick="save(\'{qid}\', this)">{"Saved ✓" if done else "Save query"}</button></section>')
    return PAGE.format(body="".join(sections))


def serve(queries: list, pools: dict, names: dict) -> None:
    query_path = {qid: path for qid, _, path in queries}

    class Handler(BaseHTTPRequestHandler):
        def reply(self, body: bytes, ctype: str):
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            parts = self.path.strip("/").split("/")
            try:
                if self.path == "/":
                    page = render(queries, pools, names, load_judgements())
                    self.reply(page.encode("utf-8"), "text/html; charset=utf-8")
                elif parts[0] == "q":
                    self.reply(query_path[parts[1]].read_bytes(), "image/jpeg")
                elif parts[0] == "p":
                    image = pools[parts[1]][int(parts[2])][0]
                    self.reply((DATA / "images_full" / image).read_bytes(), "image/jpeg")
                else:
                    self.send_error(404)
            except (KeyError, IndexError, ValueError, FileNotFoundError):
                self.send_error(404)

        def do_POST(self):
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            qid, ticked = data["qid"], set(data["cards"])
            judged = load_judgements()
            judged[qid] = {pid: i in ticked for i, (_, ids) in enumerate(pools[qid]) for pid in ids}
            save_judgements(judged)
            self.reply(b"ok", "text/plain")

        def log_message(self, *args):
            pass  # keep the terminal quiet

    url = f"http://127.0.0.1:{PORT}"
    server = HTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Judge at {url}  (Ctrl+C to stop; saved to {JUDGEMENTS})")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


def print_report(summary: dict) -> None:
    k = summary["k"]
    print(f"Judged {summary['judged']}/{summary['queries']} queries\n")
    print(f"| Model | Photos | n | P@1 | P@{k} | success@{k} |\n|---|---|---|---|---|---|")
    for model, halves in summary["models"].items():
        for half, v in halves.items():
            print(f"| {model} | {half} | {v['n']} | {v['P@1']:.3f} | {v[f'P@{k}']:.3f} | {v[f'success@{k}']:.3f} |")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", action="store_true", help="compute the metrics only")
    args = ap.parse_args()

    if args.report:  # needs only the two committed files, not the images or models
        saved = json.loads(RANKINGS.read_text(encoding="utf-8"))
        summary = summarise(saved["rankings"], load_judgements(), saved["k"])
        SUMMARY.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print_report(summary)
        return

    queries = [q for q in load_queries() if q[1] != "other"]
    missing = [str(p) for _, _, p in queries if not p.is_file()]
    if missing:
        raise SystemExit(f"{len(missing)} query images missing, e.g. {missing[0]}")
    con = sqlite3.connect(DATA / "catalog_full.db")
    rows = con.execute("SELECT id, image_path, name FROM products").fetchall()
    con.close()
    image_of = {i: path for i, path, _ in rows}
    names = {i: name for i, _, name in rows}

    print(f"Searching {len(queries)} queries with {len(MODELS)} models...", flush=True)
    rankings = compute_rankings(queries, K)
    RANKINGS.parent.mkdir(parents=True, exist_ok=True)
    RANKINGS.write_text(json.dumps({"k": K, "rankings": rankings}, indent=1), encoding="utf-8")
    pools = {qid: build_pool(qid, rankings[qid], image_of) for qid, _, _ in queries}
    print(f"{sum(map(len, pools.values()))} images to judge")
    serve(queries, pools, names)


if __name__ == "__main__":
    main()
