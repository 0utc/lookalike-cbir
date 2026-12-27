# Evaluation results (B4)

Full catalog: 6,888 products, 12 categories. Real engine, cosine similarity.

## 1. Catalog queries

`python -m eval.run_eval` (600 queries per task, seed 42, threshold disabled)

- **Category precision:** query = a product's main image; relevant = same category.
- **Same product:** query = an extra view of a product; relevant = that product.
- Products sharing the same main image (size variants) count as one item.

| Model | P@1 | P@5 | P@10 | R@1 | R@5 | R@10 | MRR@10 |
|---|---|---|---|---|---|---|---|
| MobileNetV2 | 0.972 | 0.948 | 0.933 | 0.240 | 0.318 | 0.345 | 0.274 |
| DINOv2-Small | 0.988 | 0.978 | 0.969 | 0.267 | 0.377 | 0.413 | 0.314 |

DINOv2-Small is better on every metric. Its latency is higher (see `SERVING_CHECK.md`).
Weakest categories for MobileNetV2 (P@10): chair 0.830, electronics 0.843.

Category precision is optimistic: queries are clean catalog images and the catalog holds many
near-identical variants. Same-product retrieval is much harder; the causes were not analysed.

## 2. Real photos

`python -m eval.failure_analysis` (top-1 in the right category, in-catalog photos only)

| Model | Phone photos (A) | Web photos (B) | Total |
|---|---|---|---|
| MobileNetV2 | 7/11 | 10/15 | 17/26 |
| DINOv2-Small | 9/11 | 11/15 | 20/26 |

## 3. "No relevant result" threshold

`python -m eval.calibrate_threshold` (26 in-catalog and 7 out-of-catalog photos)

| Model | Best balanced-accuracy threshold | Balanced accuracy | Leave-one-out |
|---|---|---|---|
| MobileNetV2 | 0.658 | 0.692 | 0.407 |
| DINOv2-Small | 0.631 | 0.712 | 0.497 |

The top-1 score does **not** separate in-catalog from out-of-catalog photos: the leave-one-out
accuracy is no better than chance, and the best thresholds would reject more than half of the valid photos.

**Chosen (heuristic):** permissive thresholds just below the lowest valid score.

| Model | Threshold | Out-of-catalog photos rejected |
|---|---|---|
| MobileNetV2 | 0.46 | 2/7 |
| DINOv2-Small | 0.31 | 0/7 |

These values were chosen on the same photos, so they are not an independent estimate.
They are stored in `thresholds.json` inside the `embeddings-v1` release.

## 4. Failure analysis

Figures: `figures/failures_mobilenet_v2.jpg`, `figures/failures_dinov2_small.jpg` (phone photos).

**Look-alike categories on catalog images** (600 queries, wrong top-1): chair and sofa are the main
confusion (MobileNetV2: 13 cases, DINOv2-Small: 4).

**Phone photos.** The explanations below come from looking at the figures; they were not tested.

| Query | Returned | Likely cause |
|---|---|---|
| qA03, two chairs on a wooden floor | rugs (both models) | Rug product photos are staged with a chair on a wooden floor: the scene matches more than the object |
| qA16, green prayer rug | pillow, wall art, rug | Flat patterned rectangles look alike across categories |
| qA04, dark chair in dim light (MobileNetV2) | sandals, wall art | Low contrast; a thin dark shape on a plain background |
| qA02, bed (MobileNetV2) | corner chairs, rug | White cushions and a wooden frame resemble the mattress and bed |

**Possible improvements (not implemented):** crop the object before embedding, add more varied query
photos, and combine the image with a text filter.

## 5. Limits

- The photo set is small (33 photos, one half from the web).
- Sections 1 to 4 use category membership as relevance; section 6 uses human judgements.

## 6. Human relevance judgements (B7)

`python -m eval.judge_queries --report` (26 in-catalog photos, top 5 of each model)

Relevant = same kind of object (a boot does not match a sneaker) and visibly similar in shape,
colour or style. Results of both models were pooled and shuffled, without model names or scores.

| Model | Photos | n | P@1 | P@5 | success@5 |
|---|---|---|---|---|---|
| MobileNetV2 | Phone (A) | 11 | 0.455 | 0.382 | 0.636 |
| MobileNetV2 | Web (B) | 15 | 0.400 | 0.507 | 0.600 |
| MobileNetV2 | All | 26 | 0.423 | 0.454 | 0.615 |
| DINOv2-Small | Phone (A) | 11 | 0.727 | 0.764 | 0.818 |
| DINOv2-Small | Web (B) | 15 | 0.600 | 0.653 | 0.800 |
| DINOv2-Small | All | 26 | 0.654 | 0.700 | 0.808 |

success@5 = share of queries with at least one relevant result in the top 5.

DINOv2-Small is better on every measure. Limits: one judge and only 26 queries (one query is
about 4 points). The A and B sets show different objects, so their gap does not measure
phone against web photo quality.
