## Test queries (package B, qB01-qB15)
- 15 product photos downloaded from the web (chair, lamp, pillow, jewelry, rug, shoes, beauty, electronics).
- Individual sources and licences were NOT recorded. Used only to test the search, never redistributed:
  the images are not in the Git repo (shared privately as an archive); only `docs/test_queries/B/manifest.csv` is tracked.
- Limit: clean web product photos are easier than real phone photos (domain gap not measured by this half of the set).
## Models and libraries (A2)
- MobileNetV2, torchvision weights IMAGENET1K_V2 (BSD-3-Clause): https://pytorch.org/vision/stable/models/mobilenetv2.html . Paper: Sandler et al., "MobileNetV2: Inverted Residuals and Linear Bottlenecks", CVPR 2018.
- DINOv2-Small, `facebook/dinov2-small` (Apache-2.0): https://huggingface.co/facebook/dinov2-small . Paper: Oquab et al., "DINOv2: Learning Robust Visual Features without Supervision", 2023.
- PyTorch, Hugging Face Transformers, ONNX, ONNX Runtime, Pillow, NumPy: used for extraction and serving.


## Test queries (package A, qA01-qA15)
- Own photos taken with a phone (some with a camera) by Afallah Bilal, December 2026; EXIF and GPS removed, max 512 px.
- No third-party content: committed in `docs/test_queries/A/` (see `docs/TEST_QUERIES.md`).
