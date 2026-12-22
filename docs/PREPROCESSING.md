# Preprocessing and feature extraction (A2)

One function, `core/preprocessing.py::preprocess`, is used for the catalog (offline, `scripts/a2_extract.py`)
and for the queries (serving, A3). Same code = same vector space.

| Step | Choice | Why |
|------|--------|-----|
| Decode | PIL; EXIF rotation applied; RGBA/palette transparency composited on white | Phone photos are often rotated by EXIF; ABO packshots have white backgrounds |
| Shape | Pad to a white square (no crop), then resize to 224x224, bicubic | Sofas, rugs and lamps are not square; a centre crop would cut the object |
| Values | /255, then ImageNet mean (0.485, 0.456, 0.406) and std (0.229, 0.224, 0.225), channel-first float32 | Required by both pretrained models |

| Model | Source | Layer removed / used | Dim |
|-------|--------|----------------------|-----|
| `mobilenet_v2` (core) | torchvision `MobileNet_V2_Weights.IMAGENET1K_V2` | `classifier` replaced by identity -> global-average-pooled features | 1280 |
| `dinov2_small` (opt) | Hugging Face `facebook/dinov2-small` | CLS token of the last layer (after final layer norm) | 384 |

Pipeline: PyTorch model -> ONNX export (opset 17, dynamic batch) -> parity check (max abs diff < 1e-3)
-> vectors computed with ONNX Runtime -> L2 normalisation -> `ids.npy` + `<model>.npy`.
The `.onnx` files are kept next to the vectors so the serving engine (A3) loads exactly the model that
produced the catalog vectors, without importing PyTorch.

One vector per product = its main image (`products.image_path`), rows ordered by `products.id`.
Extra views (`product_images`) are not embedded here; they are used as queries in the evaluation.

Alignment is tested in `tests/test_a2_embeddings.py`: ids equal the database ids, and 5 random rows are
recomputed from the image and compared with the stored vector.
