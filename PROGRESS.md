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
Last updated: 2026-11-24

| Task | Description | Tag | Status | Branch / PR | Notes |
|------|-------------|-----|--------|-------------|-------|
| B0 | Environment + GitHub repo setup | core | ✅ | PR #1 (merged) | |
| B1 | DB schema + OpenAPI contracts | core | 🟨 | b1/contracts | drafts done, awaiting Bilal's review at kickoff |
| B2a | Tiny catalog (500 products) | core | 🟨 | | archives downloading; due within 3 days of kickoff |
| B2b | Full catalog + DB + data docs | core | ⬜ | | |
| B3a | API core endpoints on stub | core | ⬜ | | |
| B3b | API on real engine | core | ⬜ | | |
| B3c | Filters + admin CRUD | opt | ⬜ | | |
<<<<<<< HEAD
| B4 | Evaluation (Precision@K, 2-model comparison, threshold, failures) | core+opt | ⬜ | | |
| B5 | Wireframes | core | ⬜ | | due weeks 1–2 |
=======
| B4 | Evaluation (Precision@K, 2-model comparison, threshold, failures) | core+opt | 🟨 | b4/eval-harness | harness done on stub; real engine, threshold, failures pending |
| B5 | Wireframes | core | ✅ | PR #5 (merged) |  |
>>>>>>> origin/main
| B6 | Test plan + execution | core | ⬜ | | |
| B7 | Test-query set (~15 images) + judgements | core | ⬜ | | |
| B8 | Report sections (B) | core | ⬜ | | |

**Next 3 actions (B):**
<<<<<<< HEAD
1. Kickoff with Bilal; merge both contract PRs; tag contracts-v1 (M0)
2. B2a: category/image-count script, then 500-product tiny catalog (branch b2/tiny-catalog)
3. Tiny shared PR: TASKS.md AGREED + owners + change-log acknowledgements

**Blocked / waiting on A:** none

=======
1. B7 test-query set (~15 images) + judgements
2. Kickoff, freeze contracts, tag contracts-v1 (M0)
3. B3c admin CRUD and B3b real engine, once A3 exists

**Blocked / waiting on A:** B3b, B4 real results and B3c admin need A2/A3 (real engine)
>>>>>>> origin/main
---

## PACKAGE A — Afallah Bilal — Retrieval & Interface
*Only Bilal (and his Claude) edits this section.*
Last updated: 2026-11-26

| Task | Description | Tag | Status | Branch / PR | Notes |
|------|-------------|-----|--------|-------------|-------|
| A1 | Retrieval contract + stub engine | a1/retrieval-contract | ✅ | | |
| A2 | Feature extraction (MobileNetV2; DINOv2-S optional) | core+opt | ✅ | a2/feature-extraction | vectors for 6,888 products (mobilenet_v2 1280-d, dinov2_small 384-d) + ONNX files; Release `embeddings-v1` |
| A3 | Retrieval core (+ similarity score, vector update) | core+opt | ⬜ | | |
| A4 | CPU serving check | core | ⬜ | | |
| A5 | Front-end (+ filters, similarity indicator, admin UI) | core+opt | ⬜ | | |
| A6 | Install & usage guide | core | ⬜ | | |
| A7 | Test-query set (~15 images) | core | ✅ | a7/test-queries | 18 phone photos qA01-qA15 in docs/test_queries/A/ (EXIF/GPS removed), provenance in docs/TEST_QUERIES.md; covers sofa, table, wall_art, bed missing from B's half |
| A8 | Short demo | core | ⬜ | | |
| A9 | Report sections (A) | core | ⬜ | | |

**Next 3 actions (A):**
1. A8: short demo (narrated screen recording of the main scenarios)
2. A9: report sections (A), incl. "CBIR explained", and the A7 domain-gap results
3. Waiting on B: B3b (real engine in api/main.py), B3c (admin routes), B4/B7 judgements + thresholds.json

**Blocked / waiting on B:** none

---

## Decisions log (short; details in DEVLOG.md)
- 2026-11-19 — Scope v1.0 frozen; tasks agreed (A = Bilal, B = Oussama).
- 2026-11-21 — Repo public; assignment PDF not committed; main protected (PR + 1 approval).
- Last updated: 2026-12-22
