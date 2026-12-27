"""Download and unpack the shared data artefacts (GitHub Releases) into data/.

  python scripts/fetch_data.py                 # full catalog + embeddings (what the app needs)
  python scripts/fetch_data.py --only tiny     # 500-product catalog (quick tests)

Skips what is already there. Nothing here is committed to Git (see data/README.md).
"""
import argparse
import sys
import urllib.request
import zipfile
from pathlib import Path

REPO = "https://github.com/0utc/lookalike-cbir/releases/download"
DATA = Path("data")
# name: (release tag, asset, file that proves it is installed)
ARTEFACTS = {
    "full": ("data-full-v1", "lookalike-full-catalog.zip", DATA / "catalog_full.db"),
    "embeddings": ("embeddings-v1", "embeddings-v1.zip", DATA / "embeddings" / "ids.npy"),
    "tiny": ("data-tiny-v1", "lookalike-tiny-catalog.zip", DATA / "catalog_tiny.db"),
}


def download(url: str, dest: Path) -> None:
    last = [-1]

    def progress(blocks, size, total):
        if total <= 0:
            return
        done = min(blocks * size, total)
        step = int(done * 10 / total)  # print every 10 %, keeps logs short
        if step != last[0]:
            last[0] = step
            print(f"  {done / 1e6:6.1f} / {total / 1e6:.1f} MB ({step * 10}%)", flush=True)

    urllib.request.urlretrieve(url, dest, progress)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--only", choices=list(ARTEFACTS), help="fetch just one artefact")
    ap.add_argument("--force", action="store_true", help="download again even if present")
    args = ap.parse_args()
    names = [args.only] if args.only else ["full", "embeddings"]

    DATA.mkdir(exist_ok=True)
    for name in names:
        tag, asset, marker = ARTEFACTS[name]
        if marker.exists() and not args.force:
            print(f"[{name}] already installed ({marker}), skipping")
            continue
        archive = DATA / asset
        print(f"[{name}] downloading {asset}")
        download(f"{REPO}/{tag}/{asset}", archive)
        print(f"[{name}] unpacking")
        with zipfile.ZipFile(archive) as z:
            z.extractall(DATA)
        archive.unlink()
        if not marker.exists():
            sys.exit(f"[{name}] unexpected archive layout: {marker} not found")
        print(f"[{name}] ok")
    print("Done. Next: copy .env.example to .env, then start the API (see README.md).")


if __name__ == "__main__":
    main()
