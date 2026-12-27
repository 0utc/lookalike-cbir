# Test queries (A7: my half, qA01 - qA15)

Purpose: check the search on **real photos taken with a phone**, which are harder than clean catalog images
(different background, light, angle, framing). The other half (qB01 - qB15, task B7) is made of web product photos,
see `docs/test_queries/B/manifest.csv` and `REFERENCES.md`. The two halves show **different objects**.

## Provenance and licence
- Photographed by Afallah Bilal with a family member's phone, in December 2026.
- **Own work**: no third-party image, no licence problem. The photos are committed in `docs/test_queries/A/`
  (resized to 512 px, EXIF/GPS removed by `scripts/a7_prepare_queries.py`) and may be reused for the project and the report.
- No person, face, screen or personal document is visible.

## Protocol
- One main object per photo, about half of the frame or more, no filter, normal phone resolution.
- Names: `<category>-<n>-<phone|camera>.jpg` (category = a slug of the catalog: shoes, jewelry, chair, sofa, table,
  rug, lamp, wall_art, pillow, bed, beauty, electronics).
- An object that belongs to **no catalog category** (fan, scooter, watch...) is named
  `other-<object>-<n>-phone.jpg`. These "out-of-catalog" queries are kept on purpose: they test the
  "no relevant result" rule and show which categories get confused with each other (look-alikes, for example
  a stand fan and a floor lamp). They are not counted in the category accuracy.
- Variety on purpose: plain and cluttered backgrounds, top and side views, day and evening light,
  and a few **hard cases** (partly visible object, object next to another category) used in the failure analysis.
- The files are prepared with `python scripts/a7_prepare_queries.py` (see the script header).

## Planned coverage (15 photos)
Categories missing from the B half come first.

| Category | Photos | Remark |
|----------|--------|--------|
| sofa | 2 | not covered by B |
| table | 2 | not covered by B |
| wall_art | 2 | not covered by B; one round object for the look-alike discussion |
| bed | 1 | not covered by B |
| shoes, chair, lamp, pillow, rug | 1 each | real photos to compare with the clean web photos of B |
| beauty, electronics, jewelry | 1 each | small objects, harder framing |

## Queries
<!-- A-TABLE-START -->
| id | category | object | source | taken on | original name |
|----|----------|--------|--------|----------|---------------|
| qA01 | beauty | - | phone | - | beauty-1-phone.jpg |
| qA02 | bed | - | phone | - | bed-1-phone.jpg |
| qA03 | chair | - | phone | 2026-12-26 | chair-1-phone.jpg |
| qA04 | chair | - | phone | 2026-12-26 | chair-2-phone.jpg |
| qA05 | electronics | - | phone | 2026-12-26 | electronics-1-phone.jpg |
| qA06 | lamp | - | phone | 2026-12-26 | lamp-1-phone.jpg |
| qA07 | other | fan | phone | - | other-fan-1-phone.jpg |
| qA08 | other | keyboard | phone | 2026-12-26 | other-keyboard-1-phone.jpg |
| qA09 | other | mouse | phone | 2026-12-26 | other-mouse-1-phone.jpg |
| qA10 | other | mouthwash | phone | 2026-12-26 | other-mouthwash-1-phone.jpg |
| qA11 | other | pizza_cutter | phone | 2025-08-12 | other-pizza_cutter-1-phone.jpg |
| qA12 | other | scooter | phone | 2026-04-17 | other-scooter-1-phone.jpg |
| qA13 | other | watch | phone | 2025-07-05 | other-watch-1-phone.jpg |
| qA14 | pillow | - | phone | - | pillow-1-phone.jpg |
| qA15 | pillow | - | phone | - | pillow-2-phone.jpg |
| qA16 | rug | - | phone | 2026-12-26 | rug-1-phone.jpg |
| qA17 | shoes | - | phone | 2025-02-02 | shoes-1-phone.jpg |
| qA18 | table | - | phone | 2026-12-26 | table-1-phone.jpg |
<!-- A-TABLE-END -->

## Reading the results
`python scripts/a7_prepare_queries.py --try` prints, for each model, the top-3 products with their similarity,
the number of in-catalog queries whose top-1 is in the right category, and the mean similarity of the top-1 result for
in-catalog versus out-of-catalog queries. If the two means are far apart, a threshold can separate them
(this is what B4 calibrates in `thresholds.json`).

## Limits
- 15 photos give only a rough idea (a single photo changes a percentage by 7 points). The numbers are
  indicative and are not a substitute for the catalog-based evaluation (B4).
- One photographer, one phone, a few rooms: lighting and backgrounds are not representative of all users.
- Relevance judgements of the results are written in the B7 judgements file, not here.
