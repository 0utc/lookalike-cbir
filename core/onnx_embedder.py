"""Query/catalog embedder running an ONNX model with onnxruntime (no PyTorch)."""
from pathlib import Path

import numpy as np

from core.embedding_store import DIMS, l2_normalize
from core.preprocessing import preprocess


class OnnxEmbedder:
    """Turn images into L2-normalised vectors using the ONNX file made by A2."""

    def __init__(self, onnx_path, model: str):
        import onnxruntime as ort

        if model not in DIMS:
            raise ValueError(f"unknown model: {model}")
        if not Path(onnx_path).is_file():
            raise FileNotFoundError(f"ONNX file not found: {onnx_path}")
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 2  # keeps RAM/CPU modest on small machines
        self.model = model
        self.session = ort.InferenceSession(str(onnx_path), sess_options=opts,
                                            providers=["CPUExecutionProvider"])

    def embed(self, image) -> np.ndarray:
        """Embed one image (bytes, path or PIL image). Raises ValueError if it cannot be decoded."""
        batch = preprocess(image)[None]
        out = self.session.run(None, {"input": batch})[0]
        return l2_normalize(out)[0]
