# Test plan and results (B6)

Covers the assignment's section 7 scenarios. Run on 2026-12-27 (Windows 11 laptop, 4 GB RAM, and a phone). Setup: full catalog, real engine, API on port 8000, front-end on 5173.

## 1. Automated tests

| Command | Covers | Result |
|---------|--------|--------|
| `python -m pytest -q` | API error cases (including empty catalog), engine, data integrity | 77 passed, 1 warning |
| `cd frontend && npm test` | Front-end pages, validation, errors | 13 passed (React Router future-version warnings only) |

## 2. API scenarios (real engine)

`python -m eval.run_scenarios`

| ID | Scenario | Actual | Result |
|---|---|---|---|
| H1 | Suggestions cover several categories | 24 products, 12 categories | PASS |
| H2 | Suggestions change between visits | two calls compared | PASS |
| V1 | Valid JPEG accepted | HTTP 200, 20 results | PASS |
| V2 | Valid PNG accepted | HTTP 200, 20 results | PASS |
| V3 | Valid WEBP accepted | HTTP 200, 20 results | PASS |
| R1 | Relevance across categories (mobilenet_v2): 3 of top 5 in the query category | 10/12 categories, missed: electronics, lamp | FAIL |
| K1 | Ranking sorted by score (mobilenet_v2) | 12 queries checked | PASS |
| R2 | Relevance across categories (dinov2_small): 3 of top 5 in the query category | 11/12 categories, missed: electronics | FAIL |
| K2 | Ranking sorted by score (dinov2_small) | 12 queries checked | PASS |
| E1 | Text file rejected | HTTP 415: invalid_file_type | PASS |
| E2 | File over 5 MB rejected | HTTP 413: file_too_large | PASS |
| E3 | Corrupt JPEG rejected | HTTP 422: invalid_image | PASS |
| E4 | Empty file rejected | HTTP 422: invalid_image | PASS |
| T1 | Text search alone returns results | 20 results | PASS |
| T2 | Unknown word gives 'no relevant result' | 0 results | PASS |
| T3 | Out-of-catalog photo (watch) gives 'no relevant result' | 0 results, threshold 0.46 | PASS |

14 PASS, 2 FAIL.

- R1, R2: one catalog image per category (the first product), so this is a spot check, not a measure. See `RESULTS.md` for the measured precision.
- T3: the watch was one of the photos used to choose the threshold, so this is not an independent test. MobileNetV2 rejects only 2 of 7 out-of-catalog photos (`RESULTS.md`, section 3).

## 3. Manual scenarios (browser)

| ID | Scenario | Steps | Expected | Actual | Pass/Fail |
|----|----------|-------|----------|--------|-----------|
| M1 | Home page display | Open the home page, then refresh | Product grid with several categories, different after refresh | As expected | PASS |
| M2 | Import from computer | Choose a JPEG, then search | Preview shown, results with image, name, price, similarity | As expected | PASS |
| M3 | Replace and cancel | Choose an image, replace it, cancel it | Preview updates; search disabled when nothing is entered | As expected | PASS |
| M4 | Wrong file type | Choose or drop a .txt file | Clear French error message, no search | As expected | PASS |
| M5 | Oversized image | Choose an image over 5 MB | Clear French error message, no search | As expected | PASS |
| M6 | Text + image | Image plus a keyword | Results limited to matching products | `qA15` + "cotton": as expected. `qA04` + "wooden": no results (see note) | PASS |
| M7 | Product page | Click a result, then "Trouver des produits similaires" | Details shown, then similar products | As expected | PASS |
| M8 | Network error | Stop the API, then search | "Connexion impossible" message, page stays usable | As expected | PASS |
| M9 | Desktop layout | Maximised laptop window: home, results, product | No overlap or horizontal scroll | As expected | PASS |
| M10 | Tablet layout | DevTools device mode, 768 px: same pages | No overlap or horizontal scroll | As expected | PASS |
| M11 | Phone layout | Real phone: same pages | No overlap or horizontal scroll | As expected | PASS |
| M12 | Import from phone | Real phone: "Prendre une photo", then search | Camera opens, results shown | As expected | PASS |

M6 note: text search alone finds "wooden" products, so the empty result with `qA04` is probably the image threshold (dim photo, low scores). This cause was not verified.

## 4. Relevance on real photos

See `RESULTS.md`, sections 2 and 6.
