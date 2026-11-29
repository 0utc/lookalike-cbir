"""Zip the full catalog (DB + images + attribution) for a GitHub Release asset."""
import os
import zipfile
from pathlib import Path

DATA = Path(os.environ.get("DATA_DIR", "data"))
IMAGES_DIR = DATA / "images_full"
DB_PATH = DATA / "catalog_full.db"
OUT = DATA / "lookalike-full-catalog.zip"

ATTRIBUTION = (
    "Product data and images: Amazon Berkeley Objects (ABO), Amazon.com, "
    "licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).\n"
    "This subset (6,888 products, amazon.com, max 800 per category) was selected and re-packaged "
    "for an academic project. Prices and stock are SIMULATED (seed 43), not real.\n"
)

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    z.write(DB_PATH, "catalog_full.db")
    z.writestr("ATTRIBUTION.txt", ATTRIBUTION)
    for p in sorted(IMAGES_DIR.rglob("*.jpg")):
        z.write(p, "images_full/" + p.relative_to(IMAGES_DIR).as_posix())
print(OUT, round(OUT.stat().st_size / 1e6, 1), "MB")