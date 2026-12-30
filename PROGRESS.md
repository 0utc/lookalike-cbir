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
Last updated: 2026-12-30

| Task | Description | Tag | Status | Branch / PR | Notes |
|------|-------------|-----|--------|-------------|-------|
| B0 | Environment + GitHub repo setup | core | ✅ | PR #1 (merged) | |
| B1 | DB schema + OpenAPI contracts | core | ✅ | b1/contracts | merged |
| B2a | Tiny catalog (500 products) | core | ✅ | b2/tiny-catalog | Release data-tiny-v1 |
| B2b | Full catalog + DB + data docs | core | ✅ | | 6,888 products, Release data-full-v1 |
| B3a | API core endpoints on stub | core | ✅ | b3/api-stub | |
| B3b | API on real engine | core | ✅ | b3/real-engine | 73 tests pass |
| B3c | Filters + admin CRUD | opt | ✅ | b3/admin-routes | admin routes + numbered pagination; manual checks 5/5 |
| B4 | Evaluation (Precision@K, 2-model comparison, threshold, failures) | core+opt | ✅ | b4/real-eval | docs/RESULTS.md |
| B5 | Wireframes | core | ✅ | | docs/wireframes |
| B6 | Test plan + execution | core | ✅ | b6/test-plan | docs/TEST_PLAN.md; API 14/16, manual 12/12 |
| B7 | Test-query set (~15 images) + judgements | core | ✅ | b7/judgements | 26 queries judged; docs/RESULTS.md section 6 |
| B8 | Report sections (B) | core | ✅ | b8/report | report/main.tex + report/Rapport_Lookalike.pdf |

**Next 3 actions (B):**
1. REFERENCES.md check
2. Final integration day (fresh clone, full test plan)
3. Tag v1.0

**Blocked / waiting on A:** A8 demo (needed for the final submission)

---

## PACKAGE A — Afallah Bilal — Retrieval & Interface
*Only Bilal (and his Claude) edits this section.*
Last updated: 2026-11-26

| Task | Description | Tag | Status | Branch / PR | Notes |
|------|-------------|-----|--------|-------------|-------|
| A1 | Retrieval contract + stub engine | a1/retrieval-contract | ✅ | | |
| A2 | Feature extraction (MobileNetV2; DINOv2-S optional) | core+opt | ✅ | a2/feature-extraction | vectors for 6,888 products (mobilenet_v2 1280-d, dinov2_small 384-d) + ONNX files; Release `embeddings-v1` |
| A3 | Retrieval core (+ similarity score, vector update) | core+opt | ✅ | a2/feature-extraction | engine + 8 tests; neighbours check on 60 extra-view queries: top-1 same category 52% (mobilenet_v2) / 57% (dinov2_small), same product in top 10: 42% / 47% (random baseline ≈ 8%); precise numbers come from B4 |
| A4 | CPU serving check | core | ✅ | a2/feature-extraction | ONNX Runtime FP32 kept, no int8 needed. mobilenet_v2: p50 21 ms / p95 28 ms; dinov2_small: p50 215 ms / p95 433 ms; peak RAM 1500 MB. Numbers in docs/SERVING_CHECK.md |
| A5 | Front-end (+ filters, similarity indicator, admin UI) | core+opt | ✅ | a5/frontend | React+Vite+Tailwind, theme Linen/Navy/Amber, French UI; 13 tests; admin screen follows openapi but needs B3c routes |
| A6 | Install & usage guide | core | ✅ | a6/install-guide | README rewritten + scripts/fetch_data.py; followed step by step on a fresh copy (Linux): 61 tests, API health, 13 front-end tests, build OK. To re-check on Windows during review |
| A7 | Test-query set (~15 images) | core | ✅ | a7/test-queries | 18 phone photos qA01-qA18 (11 in 9 catalog categories, 7 out-of-catalog), EXIF/GPS removed, provenance in docs/TEST_QUERIES.md. First look, top-1 in the right category: mobilenet_v2 7/11, dinov2_small 9/11; look-alikes: rug->wall_art, fan->lamp, watch->jewelry |
| A8 | Short demo | core | ⬜ | | |
| A9 | Report sections (A) | core | ⬜ | | |


"Next 3 actions (A)"
1. A8: short demo (narrated screen recording of the main scenarios)
2. A9: report sections (A), incl. "CBIR explained", model comparison and the A7 look-alike cases (rug/wall_art, fan/lamp)
3. Waiting on B: B3b (real engine in api/main.py), B3c (admin routes), B4/B7 judgements + thresholds.json
**Blocked / waiting on B:** B3b (API on the real engine: snippet in the A3 notes), B4 (threshold calibration in thresholds.json)

---

## Decisions log (short; details in DEVLOG.md)
- 2026-11-19 — Scope v1.0 frozen; tasks agreed (A = Bilal, B = Oussama).
- 2026-11-21 — Repo public; assignment PDF not committed; main protected (PR + 1 approval).
- Last updated: 2026-12-22
