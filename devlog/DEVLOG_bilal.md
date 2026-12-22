# DEVLOG — Bilal (Package A)

> Append-only, newest entry at the TOP. One entry per work session or notable event. Never delete old entries.
> Only Bilal (and their Claude) writes here. Raw material for the report: what you tried, what failed, numbers, why you chose things.

## Entry template (copy this)
```
### YYYY-MM-DD — @Bilal — Task ID — short title
**Goal:** what I set out to do
**Done:** what actually got done (commits/PRs: #12, abc1234)
**Findings / numbers:** metrics, timings, memory, surprises
**Problems & fixes:** what broke, how it was solved (or not)
**Decisions:** what was decided and why (alternatives rejected)
**Next:** what comes next / what the other person needs to know
```

---
### 2026-12-21 — @Bilal — A2 — Feature extraction code (MobileNetV2 + DINOv2-Small)
**Goal:** Produce catalog vectors in the A1 contract format, with the same preprocessing for catalog and queries.
**Done:** `core/preprocessing.py`, `core/embedding_store.py`, `scripts/a2_extract.py`, `notebooks/a2_extract_embeddings.ipynb`, `docs/PREPROCESSING.md`, `tests/test_a2_embeddings.py` (branch a2/feature-extraction). Tests without vectors: 5 pass; alignment tests skip until the vectors exist.
**Findings / numbers:** Full catalog = 6,888 products (one vector per main image). Colab/Kaggle run times and the ONNX-vs-PyTorch difference: to be filled after the run.
**Problems & fixes:** The ONNX export and model download could not be run in the authoring sandbox (no weights, not enough RAM for PyTorch): they are checked at run time by an automatic ONNX-vs-PyTorch parity test in the script.
**Decisions:** Vectors are computed with ONNX Runtime so catalog and serving use the same model file and the backend never imports PyTorch. Images are padded to a white square (no crop). DINOv2 uses the CLS token (384-d). Only the main image per product is embedded; extra views are kept for evaluation queries.
**Next:** Run the notebook, publish `embeddings-v1.zip` in a GitHub Release, then A3 (real engine).

### 2026-11-26 — @Bilal — A1 — Contrat embeddings + stub
**Goal:** Écrire le contrat des embeddings et un faux moteur pour débloquer l'API de B.
**Done:** docs/CONTRACT_EMBEDDINGS.md, core/engine.py, core/stub_engine.py, tests/test_stub_engine.py (6 tests OK).
**Problems & fixes:** fichier de test créé dans core/ au lieu de tests/, déplacé.
**Decisions:** le moteur renvoie (id, score) seulement; l'API filtre en SQL puis passe candidate_ids.
**Next:** A2 (extraction des vecteurs avec MobileNetV2, notebook Kaggle).