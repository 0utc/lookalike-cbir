# DEVLOG — Oussama (Package B)

> Append-only, newest entry at the TOP. One entry per work session or notable event. Never delete old entries.
> Only Oussama (and their Claude) writes here. Raw material for the report: what you tried, what failed, numbers, why you chose things.

## Entry template (copy this)
```
### YYYY-MM-DD — @Oussama — Task ID — short title
**Goal:** what I set out to do
**Done:** what actually got done (commits/PRs: #12, abc1234)
**Findings / numbers:** metrics, timings, memory, surprises
**Problems & fixes:** what broke, how it was solved (or not)
**Decisions:** what was decided and why (alternatives rejected)
**Next:** what comes next / what the other person needs to know
```

---
### 2026-12-30 — @Oussama — B8 — Report sections (B) and cover page
**Goal:** Add my sections to Bilal's LaTeX report and produce the final PDF.
**Done:** report/main.tex: need analysis, data, database (ER diagram), API, wireframes, admin routes, evaluation protocol, test plan, data and evaluation limits, part B summary. New framed cover page with three logos. Images gathered in report/figures/. Branch b8/report.
**Findings / numbers:** Checked in catalog_full.db: only 18 of 6,888 products have a description, so text search relies mostly on name and brand.
**Problems & fixes:** Logos looked unequal despite equal boxes; the middle one is scaled up. *.jpeg is git-ignored under report/, so the phone screenshot was renamed to .jpg. Phone photo dates in TEST_QUERIES.md include 2025, so the report no longer says December 2026.
**Decisions:** MobileNetV2 stays the default model (speed); DINOv2-Small is presented as the more accurate option, with no code change. Compiled with pdfLaTeX (TeXworks + MiKTeX).
**Next:** REFERENCES.md check, then final integration day (fresh clone, full test plan, tag v1.0).

### 2026-12-28 — @Oussama — B3c — Admin routes and admin page pagination
**Goal:** Add product create, update and delete to the API, keeping the search vectors in sync.
**Done:** api/admin.py, write methods in api/repository.py, router added in api/main.py, tests/test_admin.py, numbered pagination (frontend/src/components/Pagination.jsx, pages/Admin.jsx). Branch b3/admin-routes.
**Findings / numbers:** pytest passes (18 new tests). Manual checks on a copy of the data: 5/5 pass (wrong token, add, search with both models, edit price and image, delete).
**Problems & fixes:** The admin list had 345 pages with only previous/next, so numbered pages were added. Known limit: the admin screen does not send empty fields, so an existing brand or description cannot be cleared.
**Decisions:** Vectors are updated inside the DB transaction, so an engine error rolls the change back. Uploaded images go to images_full/admin/ under random names; only those are deleted, because dataset images can be shared between products. An empty ADMIN_TOKEN disables the admin routes. No brand-list endpoint (not in the contract).
**Next:** B8 report sections.

### 2026-12-27 — @Oussama — B6 — Test plan and execution
**Goal:** Run the assignment's section 7 scenarios and record real results.
**Done:** docs/TEST_PLAN.md, eval/run_scenarios.py, eval/results/api_scenarios.json. Branch b6/test-plan.
**Findings / numbers:** pytest 77 passed; front-end 13 passed; API scenarios 14 PASS, 2 FAIL; manual M1-M12 all PASS (desktop, tablet width, phone).
**Problems & fixes:** Node.js was missing: portable copy in project\tools\node, npm cache in cache\npm. R1/R2 fail on electronics (both models) and lamp (MobileNetV2), one image per category. Text "wooden" with photo qA04 returned nothing (probably the threshold, not verified).
**Decisions:** Kept the FAILs and the pass rule; reported as limits.
**Next:** B3c admin routes.

### 2026-12-27 — @Oussama — B7 — Relevance judgements
**Goal:** Judge the top results of both models on the real test photos.
**Done:** eval/judge_queries.py (local web page + report), tests/test_judge_queries.py, eval/judgements.csv, docs/RESULTS.md section 6. Branch b7/judgements.
**Findings / numbers:** 26 in-catalog queries. P@5: 0.454 (mobilenet_v2) / 0.700 (dinov2_small). P@1: 0.423 / 0.654. success@5: 0.615 / 0.808.
**Problems & fixes:** Category membership is too lenient as a relevance criterion (a boot is not a sneaker), so a stricter rule was used.
**Decisions:** Pooled, shuffled, model-blind judging of the top 5. The 7 out-of-catalog photos are excluded.
**Next:** B6 test plan. DINOv2-Small is more relevant but slower (see SERVING_CHECK.md): discuss in the report.

### 2026-12-27 — @Oussama — B4 — Evaluation, threshold and failure analysis
**Goal:** Compare both models on the real engine, calibrate "no relevant result", analyse failures.
**Done:** eval/run_eval.py on the real engine, eval/calibrate_threshold.py, eval/failure_analysis.py, tests/test_eval_twins.py, docs/RESULTS.md, two figures, thresholds.json added to the embeddings-v1 release. Branch b4/real-eval.
**Findings / numbers:** 600 queries: P@10 0.933 (mobilenet_v2) / 0.969 (dinov2_small); same-product R@10 0.345 / 0.413. Real photos top-1 right category: 17/26 / 20/26. Threshold leave-one-out balanced accuracy: 0.407 / 0.497.
**Problems & fixes:** Top-1 similarity does not separate in-catalog from out-of-catalog photos. Size variants share images, so they count as one item.
**Decisions:** Permissive heuristic thresholds (0.46 / 0.31) instead of the "best" ones, which reject most valid photos.
**Next:** B7 relevance judgements, then B6 test plan.

### 2026-12-27 — @Oussama — B2 — HTML entities in product names
**Goal:** Remove HTML codes (e.g. "Ombr&eacute;") shown in product names.
**Done:** scripts/fix_entities.py (in-place fix of the existing DBs), b2a_build_tiny.py now decodes names and brands on rebuild, docs/DATA.md updated, both release zips re-uploaded. Branch b2/fix-html-entities.
**Findings / numbers:** 42 rows fixed in the full catalog, 1 in the tiny one; a second run fixes 0. 73 tests pass.
**Problems & fixes:** The build script cleaned descriptions but not names or brands.
**Decisions:** Fix in place so product ids and embeddings stay valid. Branches are stacked while PRs wait for review.
**Next:** B4 on the real engine. Anyone with an old copy of the data can refresh it with fetch_data.py --force.

### 2026-12-27 — @Oussama — B3b — API on the real engine
**Goal:** Replace the stub with the real retrieval engine in the API.
**Done:** api/engine_factory.py (real engine if vectors exist, stub with a warning otherwise), EMBEDDINGS_DIR added to settings, search runs in a thread pool, tests/test_api_engine.py. Branch b3/real-engine.
**Findings / numbers:** 73 tests pass. Neighbour check on 60 extra-view queries (full catalog): top-1 same category 52% (mobilenet_v2) / 57% (dinov2_small), same product in top 10: 42% / 47%, identical to Bilal's run. Real photo qA03 (two chairs, side view): top-3 are all rugs with both models (top-1 score 0.54 / 0.48).
**Problems & fixes:** Local main was outdated (no retrieval_engine.py); fixed by merging origin/main. Found HTML entities in some product names (e.g. "Ombr&eacute;") and size variants sharing one image (ids 4087 and 4110).
**Decisions:** The API refuses to start if embedding ids do not match the catalog ids, to avoid silently wrong results.
**Next:** Fix HTML entities in names (ids unchanged), then B4 on the real engine: metrics, threshold calibration, failure analysis (include qA03). Account for shared images in same-product Recall@K.

### 2026-11-29 — @Oussama — B4a — Evaluation harness on the stub
**Goal:** Engine-independent evaluation harness (Precision@K, same-product Recall@K, MRR), validated on the stub before the real vectors exist.
**Done:** eval/metrics.py (precision_at_k, hit_at_k, reciprocal_rank), eval/run_eval.py (category task + same-product task, JSON output in eval/results/, markdown table), tests/test_eval_metrics.py. Branch b4/eval-harness.
**Findings / numbers:** Stub, full catalog, 200 queries, seed 42: P@1/5/10 = 0.100/0.099/0.103; R@1/5/10 = 0.000/0.005/0.005; MRR@10 = 0.001. This is chance level, so there is no leak (the query product is excluded from the candidates). Both models are identical because the stub ignores `model`.
**Problems & fixes:** None.
**Decisions:** Task 1 query = main image, relevant = same category, query product excluded. Task 2 query = a random extra view from product_images, relevant = that product. Missing result slots count as misses in P@K. Stub threshold set to 0 so the raw ranking is evaluated. Stub results are not committed.
**Next:** Plug in the real engine in make_engine() once A3 exists. Add threshold calibration, text+image comparison and the failure analysis. Then B7 test queries.
### 2026-11-29 — @Oussama — B7 — Test-query set (my half), photos prepared
**Goal:** Prepare my half of the test-query set (~15 images) with a manifest, ready for relevance judgements once the real engine exists.
**Done:** scripts/b7_prepare_queries.py (resize to 512 px max, EXIF stripped, manifest), scripts/pack_queries.py, tests/test_b7_names.py, REFERENCES.md section, .gitignore rule. 15 queries in docs/test_queries/B/ (0.50 MB): beauty 1, chair 3, electronics 1, jewelry 2, lamp 2, pillow 2, rug 1, shoes 3. Branch b7/test-queries.
**Findings / numbers:** All 15 are web images (0 phone photos). Manifest columns: id, file, category, source, original_name, width, height.
**Problems & fixes:** Three file names were not catalog slugs (case, perfume, ring); renamed to electronics, beauty, jewelry. The script rejects any name that is not a valid slug.
**Decisions:** Sources and licences of the web images were not recorded, so the images are NOT committed (public repo): .gitignore excludes docs/test_queries/**/*.jpg, only manifest.csv is tracked, images shared as data/lookalike-test-queries-B.zip. Limit for the report: clean web product photos are easier than real phone photos; hard cases (look-alike categories) are missing from this half.
**Next:** Relevance judgements (eval/judge_queries.py) once A3 exists. Optionally add 3 to 5 phone photos later. Then B6 test plan.

### 2026-11-29 — @Oussama — B3a — API core endpoints on the stub
**Goal:** FastAPI app implementing docs/openapi.yaml on top of the stub engine, with server-side image validation and one test per error case.
**Done:** api/ package (settings, errors, validation, repository, main) and tests/conftest.py + tests/test_api.py. Tests build their own temporary DB, so they run without the real catalog. Branch b3/api-stub, PR open.
**Findings / numbers:** Contracts (CONTRACT_DB, CONTRACT_EMBEDDINGS, openapi) are consistent; no contract change needed.
**Problems & fixes:** Gaps handled in the API only: image_url = "/images/" + image_path (IMAGES_DIR mounted at /images); empty candidate_ids returns an empty result without calling the engine; in_stock=false means no filter; text search is AND over words in name/brand/description.
**Decisions:** Validation order is 413 (size), 415 (magic bytes, not file name), 422 (does not decode). Errors use the openapi Error shape. Catalog is English while the UI is French, so French keywords find nothing: limit to report in B8.
**Next:** B3b when A3 exists; meanwhile B4 harness on the stub, then B7 test queries; kickoff + contracts-v1 tag (M0).

### 2026-11-29 — @Oussama — B2b / B5 — Full catalog built, toys dropped, wireframes done
**Goal:** Build the full catalog, settle the toys gap, and produce the wireframes.
**Done:** B5: docs/wireframes (HTML + PDF, home/results/product/admin, desktop+mobile, M10 error states, API annotations), PR open. B2b: scripts/b2b_toys_check.py, b2b_counts.py, b2b_build_full.py, pack_full.py, tests/test_full_catalog.py. Merged Bilal's A1 PR #6 (embeddings contract + stub engine). Release data-full-v1.
**Findings / numbers:** Toy-like listings: amazon.in 50, amazon.com 15, others <=16 (mostly video-game accessories, slime, pet toys). 8,927 usable candidates on amazon.com; cap 800/category gives 6,888 products and 16,780 images (all 256 px). Zip size: 136.4 MB.
**Problems & fixes:** My wireframe commits landed on local main instead of the branch (checkout failed on a dirty PROGRESS.md); fixed by moving the branch pointer and resetting local main to origin/main.
**Decisions:** Toys category dropped (does not exist in ABO). No marketplace pooling. Cap 800/category to avoid shoes dominating (23%). Full catalog ~6.9k, below the 15-20k scope target; recorded in SCOPE v1.3.
**Next:** Read A1 (docs/CONTRACT_EMBEDDINGS.md + stub) and start B3a on it; kickoff + contracts-v1 tag (M0); B4 harness.

### 2026-11-25 — @Oussama — B2a — Tiny catalog (500 products) built, merged and released
**Goal:** Build a balanced 500-product catalog from ABO with >=2 images per product, SQLite per CONTRACT_DB.md, and share it with Bilal.
**Done:** scripts/b2a_explore.py (stream listings, stats), scripts/b2a_build_tiny.py (seeded sample, image extraction, DB fill), scripts/pack_tiny.py, tests/test_tiny_catalog.py (4 passed). B1 contracts PR and tiny-catalog PR merged. Catalog zipped and published as GitHub Release data-tiny-v1. Added docs/DATA.md and SCOPE v1.2 (CC BY 4.0, amazon.com) in branch b2/data-doc.
**Findings / numbers:** 147,702 listings in total. amazon.in = 76,433 listings, of which 64,609 (85%) are CELLULAR_PHONE_CASE, so unusable as a balanced base. amazon.com = 19,616 listings, 384 product_types, 8,927 candidates in our 12 categories. Catalog: 12 categories, 41-42 products each, 1419 images, all 256 px max side. Toys: about 15 toy-like listings on amazon.com (7 are VIDEO_GAME_ACCESSORIES), so there is no toys category. Electronics is only accessories (phone cases, wireless accessories, office electronics).
**Problems & fixes:** Keyword buckets were misleading ("HAIR" matches CHAIR, "PHONE" matches phone cases), so the final mapping uses exact product_type values. images.csv.gz is a separate download (not in the image tar) and is needed for image_id -> path. docs/DATA.md had never been created, so it was added late.
**Decisions:** Marketplace = amazon.com (item_id unique, so source_id = item_id stays; pooling marketplaces would need domain in the key). 12 fine-grained categories with fixed quotas; seed 42 for selection, seed 43 (SEED+1) for prices/stock. Grocery excluded (packaging photos). Toys gap and thin electronics documented; B2b decision (drop toys / check other marketplaces / supplement) still open. Rule agreed: Bilal's PR approval counts as acknowledgement of the changes described in the PR.
**Next:** B5 wireframes (A5 depends on them), then B3a on the stub once A1 exists, then B2b. Kickoff session with Bilal and contract freeze (tag contracts-v1) still to do.

### 2026-11-24 — @Oussama — B2a prep — ABO licence and download route verified
**Goal:** Verify the ABO source, licence and download route before building the tiny catalog.
**Done:** Read the AWS Open Data registry page and the official ABO READMEs. Measured archive sizes with HTTP HEAD. Started downloading both archives to data\raw\.
**Findings / numbers:** Licence is CC BY 4.0 since 2023 (the paper, blog and AWS Marketplace still say CC BY-NC). Attribution: Amazon.com for the data; Guillaumin, Dideriksen, Deng, Arora, Collins, Malik for the dataset. We must say what we changed. abo-listings.tar = 87,480,320 B; abo-images-small.tar (256 px) = 3,253,381,120 B (about 3 GiB). Listings are 16 gzip JSON-lines files with multilingual fields (item_name, brand, item_id).
**Problems & fixes:** My earlier assumptions were wrong: SCOPE says non-commercial, and the GitHub Pages URL does not exist. The README recommends archives over per-image CDN URLs, so we use the archives.
**Decisions:** Use the archives, stored on O: under data\raw\ only (never C:). Extract only the selected images from the tar. DATA.md must credit the source and list our changes (resize, category mapping, simulated prices).
**Next:** Read the rest of the listings and images READMEs (category and image fields), write the B2a script (count products by category and image count), build the 500-product tiny catalog on branch b2/tiny-catalog.

### 2026-11-24 — @Oussama — B1 / M0 — Contract drafts and kickoff plan
**Goal:** Draft the DB and OpenAPI contracts and plan the kickoff session with Bilal.
**Done:** B0 closed (PR #1 merged, Bilal approved). Branch b1/contracts with docs/CONTRACT_DB.md (categories, products, product_images) and docs/openapi.yaml (catalog, text/image search, admin CRUD), validated with openapi-spec-validator. Kickoff agenda prepared.
**Findings / numbers:** Setup facts for the report/README: Python 3.11.9 at O:\TechTools\Tools\Python311 (not on PATH); each new shell needs .venv activation then scripts\env.ps1.
**Problems & fixes:** TASKS.md still says "package choice pending" and two change-log lines wait for Bilal's acknowledgement; to be fixed in one small shared PR after kickoff.
**Decisions:** products.id is AUTOINCREMENT and is the key in ids.npy. SearchEngine returns (id, score) only; the API joins with the DB. One image-search endpoint with optional q (text filters, image ranks). Admin protected by a shared X-Admin-Token. Currency EUR is a placeholder. Prices and stock simulated. All still drafts until Bilal reviews.
**Next:** Kickoff with Bilal, merge both contract PRs, tag contracts-v1 (M0). Then B2a: verify the ABO route and licence on the official page, count categories, build the 500-product tiny catalog within 3 days.

### 2026-11-21 — @Oussama — B0 — Environment and GitHub repo
**Goal:** Working dev environment on a 4 GB laptop and the shared GitHub repo with protected main.
**Done:** Python 3.11.9 installed on O: (per-user, not on PATH). Repo `0utc/lookalike-cbir` cloned into project\lookalike-cbir. Skeleton, .gitignore, .env.example, scripts/env.ps1 (redirects pip/HF/torch/temp caches into cache\), venv and base requirements.txt (fastapi, uvicorn, sqlalchemy, pillow, numpy, pandas, scikit-learn, matplotlib, httpx, pytest, ruff) installed. Initial commit c6f595b. Ruleset protect-main active: PR required, 1 approval, no force push, no deletion. Direct push to main tested and rejected (GH013).
**Findings / numbers:** C: free space went 11.8 GB to 8.7 GB during setup; cause is the Windows page file (5.1 GB allocated, ~3 GB used) under 4 GB RAM pressure, not our installs. Old pip cache on C: is ~158 MB.
**Problems & fixes:** conda base shadowed python (3.13), so we used a separate Python 3.11.9 and a venv. GitHub Free does not enforce protection on private repos and the Student Pack is not available yet (no school ID), so the repo was made public.
**Decisions:** Repo public. Assignment PDF never committed (git-ignored). Commit email is the GitHub noreply address, set per repo. Requirements are unpinned for now; pin with pip freeze later.
**Next:** Bilal accepts the invitation and reviews this PR. Then kickoff session, B1 contracts, B2 tiny catalog within 3 days.

### 2026-11-19 — @Oussama — Kickoff — Scope and tasks agreed
**Goal:** Fix what we build and who does what.
**Done:** `SCOPE.md` frozen (approved 2026-11-16 by Oussama, 2026-11-19 by Bilal). `TASKS.md` agreed: Bilal = Package A, Oussama = Package B. Separate devlog files per person.
**Findings / numbers:** —
**Problems & fixes:** —
**Decisions:** Project = "Lookalike". Catalog = Amazon Berkeley Objects subset. Models = MobileNetV2 (core) + DINOv2-Small (optional comparison). Back-end FastAPI (final) + SQLite, front-end React + Vite. Only the assignment's required and optional items are planned. Deadline unknown ("a few days after the final exam").
**Next:** Oussama sets up the environment and the GitHub repo (B0), then kickoff session and contracts (B1 / A1).
