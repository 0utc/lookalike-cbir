"""Settings read from environment / .env (never hard-code paths)."""
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


@dataclass
class Settings:
    db_path: Path
    images_dir: Path
    admin_token: str
    embeddings_dir: Optional[Path] = None


def load_settings() -> Settings:
    load_dotenv()
    data = Path(os.environ.get("DATA_DIR", "data"))
    return Settings(
        db_path=Path(os.environ.get("DB_PATH", data / "catalog_tiny.db")),
        images_dir=Path(os.environ.get("IMAGES_DIR", data / "images")),
        admin_token=os.environ.get("ADMIN_TOKEN", ""),
        embeddings_dir=Path(os.environ.get("EMBEDDINGS_DIR", data / "embeddings")),
    )