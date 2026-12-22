"""Image preprocessing shared by the catalog (offline) and the queries (serving).

The SAME function must be used on both sides, otherwise catalog vectors and query
vectors live in different spaces and the cosine similarity is meaningless.
Only PIL and NumPy are used here: no PyTorch (the backend never imports it).

Pipeline (see docs/PREPROCESSING.md):
  decode -> fix EXIF rotation -> RGB (transparent pixels become white)
  -> pad to a square with white -> resize to 224x224 (bicubic)
  -> scale to [0, 1] -> ImageNet mean/std -> channel-first float32.
"""
import io
from pathlib import Path
from typing import Union

import numpy as np
from PIL import Image, ImageOps

SIZE = 224
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

ImageSource = Union[str, Path, bytes, "io.IOBase", Image.Image]


def load_image(source: ImageSource) -> Image.Image:
    """Open an image (path, bytes, file object or PIL image) as an RGB PIL image.

    Raises ValueError if the data cannot be decoded as an image.
    """
    try:
        if isinstance(source, Image.Image):
            img = source
        elif isinstance(source, (bytes, bytearray)):
            img = Image.open(io.BytesIO(source))
        else:
            img = Image.open(source)
        img.load()
    except Exception as exc:  # PIL raises several exception types
        raise ValueError(f"cannot decode image: {exc}") from exc
    img = ImageOps.exif_transpose(img)
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        background = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        img = Image.alpha_composite(background, rgba)
    return img.convert("RGB")


def pad_to_square(img: Image.Image, fill: int = 255) -> Image.Image:
    """Centre the image on a white square so that nothing is cropped."""
    w, h = img.size
    side = max(w, h)
    if w == h:
        return img
    canvas = Image.new("RGB", (side, side), (fill, fill, fill))
    canvas.paste(img, ((side - w) // 2, (side - h) // 2))
    return canvas


def preprocess(source: ImageSource) -> np.ndarray:
    """Return a float32 array of shape (3, 224, 224), ready for the models."""
    img = pad_to_square(load_image(source))
    img = img.resize((SIZE, SIZE), Image.Resampling.BICUBIC)
    arr = np.asarray(img, dtype=np.float32) / 255.0
    arr = (arr - MEAN) / STD
    return np.ascontiguousarray(arr.transpose(2, 0, 1))


def preprocess_batch(sources) -> np.ndarray:
    """Stack several images into one array of shape (N, 3, 224, 224)."""
    return np.stack([preprocess(s) for s in sources]).astype(np.float32)
