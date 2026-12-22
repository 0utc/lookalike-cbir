# CPU serving check (A4)

Machine: Windows AMD64, 4 logical CPUs, 17.1 GB RAM. Python 3.11.17.
Catalog: 6888 products. Queries: 50 extra-view images per model. Backend runs ONNX Runtime (CPU), no PyTorch.

Engine load (vectors + index): 0.30 s. Process RAM before loading: 49 MB.

| Model | RAM after first query (MB) | p50 (ms) | p95 (ms) | max (ms) |
|-------|---------------------------|----------|----------|----------|
| mobilenet_v2 | 189 | 21 | 28 | 93 |
| dinov2_small | 294 | 215 | 433 | 578 |

Peak RAM of the process: 299 MB.

## Decision
Peak RAM < 1500 MB and p95 < 1 s on this machine: ONNX Runtime FP32 is kept; no quantisation needed.
