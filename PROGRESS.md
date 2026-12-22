# PROGRESS — Lookalike (CBIR e-commerce)

> Shared status board. **Each person edits ONLY their own section** (to avoid merge conflicts).
> The milestones table is updated by whoever reaches the milestone, after telling the other person.
> Task IDs come from `TASKS.md`. What happened goes in your own devlog:
> `devlog/DEVLOG_oussama.md` and `devlog/DEVLOG_bilal.md`.
> Deadline: **TBD** — "a few days after the professor's final exam". Add real dates as soon as it is announced.

Legend: ⬜ todo · 🟨 in progress · ✅ done · ⛔ blocked

## Milestones (shared)
| ID | Milestone | Target date | Status |
|----|-----------|-------------|--------|
| M0 | Kickoff: repo skeleton, 3 contracts frozen and reviewed by both | | ⬜ |
| M1 | End-to-end with stub; tiny catalog (500 products) searchable | | ⬜ |
| M2 | All [core] tasks working (swap one task) | | ⬜ |
| M3 | Chosen optional (§10) extensions working | | ⬜ |
| M4 | All tests run, demo recorded | | ⬜ |
| M5 | Report merged, `v1.0` tagged, submitted | | ⬜ |

## Shared tasks
| Task | Status | Notes |
|------|--------|-------|
| Kickoff session (repo skeleton, read contracts together) | ⬜ | |
| REFERENCES.md kept up to date | ⬜ | |
| Final integration day (fresh clone, full test plan, report merge, tag) | ⬜ | |

---

## PACKAGE B — Aissati Oussama — Data, API & Evaluation
*Only Oussama (and his Claude) edits this section.*
Last updated: 2026-11-29

| Task | Description | Tag | Status | Branch / PR | Notes |
|------|-------------|-----|--------|-------------|-------|
| B0 | Environment + GitHub repo setup | core | ✅ | PR #1 (merged) | |
| B1 | DB schema + OpenAPI contracts | core | ✅ | PR #2 (merged) | contracts merged; freeze at kickoff (M0) |
| B2a | Tiny catalog (500 products) | core | ✅ | b2/tiny-catalog (merged) | release data-tiny-v1; 500 products, 12 categories |
| B2b | Full catalog + DB + data docs | core | ✅ | b2/full-catalog | release data-full-v1; 6,888 products, toys dropped |
| B3a | API core endpoints on stub | core | ✅ | b3/api-stub (PR open) | endpoints on stub, pytest per error case |
| B3b | API on real engine | core | ⬜ | | |
| B3c | Filters + admin CRUD | opt | ⬜ | | |
| B4 | Evaluation (Precision@K, 2-model comparison, threshold, failures) | core+opt | 🟨 | b4/eval-harness | harness done on stub; real engine, threshold, failures pending |
| B5 | Wireframes | core | ✅ | PR #5 (merged) |  |
| B6 | Test plan + execution | core | ⬜ | | |
| B7 | Test-query set (~15 images) + judgements | core | 🟨 | b7/test-queries | 15 queries prepared (web, not in Git); judgements wait for A3 |
| B8 | Report sections (B) | core | ⬜ | | |

**Next 3 actions (B):**
1. B7 test-query set (~15 images) + judgements
2. Kickoff, freeze contracts, tag contracts-v1 (M0)
3. B3c admin CRUD and B3b real engine, once A3 exists

**Blocked / waiting on A:** B3b, B4 real results and B3c admin need A2/A3 (real engine)
---

## PACKAGE A — Afallah Bilal — Retrieval & Interface
*Only Bilal (and his Claude) edits this section.*
Last updated: 2026-12-21

| Task | Description | Tag | Status | Branch / PR | Notes |
|------|-------------|-----|--------|-------------|-------|
| A1 | Retrieval contract + stub engine | a1/retrieval-contract | ✅ | | |
| A2 | Feature extraction (MobileNetV2; DINOv2-S optional) | core+opt | 🟨 | a2/feature-extraction | code + tests + notebook done; waiting for the Colab run (vectors). Passes to ✅ when `data/embeddings/` is produced and tests pass |
| A3 | Retrieval core (+ similarity score, vector update) | core+opt | ⬜ | | |
| A4 | CPU serving check | core | ⬜ | | |
| A5 | Front-end (+ filters, similarity indicator, admin UI) | core+opt | ⬜ | | |
| A6 | Install & usage guide | core | ⬜ | | |
| A7 | Test-query set (~15 images) | core | ⬜ | | |
| A8 | Short demo | core | ⬜ | | |
| A9 | Report sections (A) | core | ⬜ | | |

**Next 3 actions (A):**
1. A2: run `notebooks/a2_extract_embeddings.ipynb` on Colab, publish `embeddings-v1.zip` as a GitHub Release asset (then A2 = ✅)
2. A3: real engine in `core/` (same interface as the stub), then B can plug it into the API
3. A4: RAM/latency check of the ONNX models on a 4 GB machine

**Blocked / waiting on B:** none

---

## Decisions log (short; details in DEVLOG.md)
- 2026-12-21 — A2: serving uses ONNX Runtime (no PyTorch in the backend); one preprocessing function for catalog and queries (`core/preprocessing.py`); details in `docs/PREPROCESSING.md`.
- 2026-11-19 — Scope v1.0 frozen; tasks agreed (A = Bilal, B = Oussama).
- 2026-11-21 — Repo public; assignment PDF not committed; main protected (PR + 1 approval).

