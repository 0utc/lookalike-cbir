"""A2: compute catalog embeddings (MobileNetV2 and/or DINOv2-Small).

For each model:
  1. build the PyTorch model WITHOUT its classification layer;
  2. export it to ONNX (dynamic batch) and check ONNX == PyTorch on a few images;
  3. run the ONNX model with onnxruntime on every main product image
     (same code path as the serving engine, A3);
  4. L2-normalise and save ids.npy + <model>.npy (docs/CONTRACT_EMBEDDINGS.md).

Run (GPU not needed):
  python scripts/a2_extract.py --db data/catalog_full.db --images data/images_full \
      --out data/embeddings --models mobilenet_v2 dinov2_small

Use --limit 200 for a quick smoke test and --random-weights to test the code
without downloading pretrained weights (vectors are then meaningless).
"""
import argparse
import sqlite3
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.embedding_store import DIMS, l2_normalize, save_embeddings
from core.preprocessing import preprocess_batch


def build_torch_model(name: str, random_weights: bool):
    """Return a torch module mapping (B,3,224,224) -> (B,D) feature vectors."""
    import torch

    if name == "mobilenet_v2":
        import torchvision

        weights = None if random_weights else torchvision.models.MobileNet_V2_Weights.IMAGENET1K_V2
        model = torchvision.models.mobilenet_v2(weights=weights)
        model.classifier = torch.nn.Identity()  # remove the final classification layer -> 1280-d
        return model.eval()

    if name == "dinov2_small":
        from transformers import Dinov2Config, Dinov2Model

        if random_weights:
            cfg = Dinov2Config(hidden_size=384, num_hidden_layers=12, num_attention_heads=6)
            backbone = Dinov2Model(cfg)
        else:
            backbone = Dinov2Model.from_pretrained("facebook/dinov2-small")

        class ClsEmbedding(torch.nn.Module):
            """CLS token of the last layer (after the final layer norm) -> 384-d."""

            def __init__(self, bb):
                super().__init__()
                self.bb = bb

            def forward(self, x):
                return self.bb(pixel_values=x).last_hidden_state[:, 0]

        return ClsEmbedding(backbone).eval()

    raise ValueError(f"unknown model: {name}")


def export_onnx(model, path: Path) -> None:
    import torch

    dummy = torch.zeros(1, 3, 224, 224)
    kwargs = {
        "input_names": ["input"],
        "output_names": ["embedding"],
        "dynamic_axes": {"input": {0: "batch"}, "embedding": {0: "batch"}},
        "opset_version": 17,
    }
    with torch.no_grad():
        try:
            torch.onnx.export(model, dummy, str(path), dynamo=False, **kwargs)
        except TypeError:  # older torch without the `dynamo` argument
            torch.onnx.export(model, dummy, str(path), **kwargs)


def check_parity(model, session, batch: np.ndarray) -> float:
    """Max absolute difference between PyTorch and ONNX outputs on `batch`."""
    import torch

    with torch.no_grad():
        ref = model(torch.from_numpy(batch)).numpy()
    out = session.run(None, {"input": batch})[0]
    return float(np.abs(ref - out).max())


def load_rows(db: Path, limit):
    con = sqlite3.connect(db)
    rows = con.execute("SELECT id, image_path FROM products ORDER BY id").fetchall()
    con.close()
    return rows[:limit] if limit else rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--db", required=True)
    ap.add_argument("--images", required=True, help="folder that image_path is relative to")
    ap.add_argument("--out", required=True, help="output folder for .npy and .onnx files")
    ap.add_argument("--models", nargs="+", default=["mobilenet_v2"], choices=list(DIMS))
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--limit", type=int, default=0, help="only the first N products (smoke test)")
    ap.add_argument("--random-weights", action="store_true", help="testing only")
    args = ap.parse_args()

    import onnxruntime as ort

    rows = load_rows(Path(args.db), args.limit)
    ids = np.array([r[0] for r in rows], dtype=np.int64)
    paths = [Path(args.images) / r[1] for r in rows]
    missing = [p for p in paths if not p.is_file()]
    if missing:
        raise SystemExit(f"{len(missing)} images missing, e.g. {missing[0]}")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    print(f"{len(ids)} products, models: {args.models}")

    for name in args.models:
        t0 = time.time()
        model = build_torch_model(name, args.random_weights)
        onnx_path = out / f"{name}.onnx"
        export_onnx(model, onnx_path)
        session = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
        diff = check_parity(model, session, preprocess_batch(paths[:8]))
        print(f"[{name}] ONNX vs PyTorch max abs diff = {diff:.2e}")
        if diff > 1e-3:
            raise SystemExit(f"[{name}] ONNX export does not match PyTorch (diff {diff})")
        del model

        chunks = []
        for i in range(0, len(paths), args.batch):
            batch = preprocess_batch(paths[i:i + args.batch])
            chunks.append(session.run(None, {"input": batch})[0])
            if (i // args.batch) % 20 == 0:
                print(f"[{name}] {i + len(batch)}/{len(paths)}  ({time.time() - t0:.0f}s)", flush=True)
        vectors = l2_normalize(np.concatenate(chunks))
        save_embeddings(out, ids, vectors, name)
        print(f"[{name}] saved {vectors.shape} in {time.time() - t0:.0f}s -> {out}")


if __name__ == "__main__":
    main()
