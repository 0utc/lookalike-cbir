"""Zip my test-query images + manifest for sharing (not committed: licences unknown)."""
import zipfile
from pathlib import Path

SRC = Path("docs/test_queries/B")
OUT = Path("data/lookalike-test-queries-B.zip")
NOTE = ("Test queries collected from the web for academic testing only. "
        "Individual sources and licences were not recorded. Not for redistribution.\n")

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("NOTICE.txt", NOTE)
    for p in sorted(SRC.iterdir()):
        z.write(p, p.name)
print(OUT, round(OUT.stat().st_size / 1e6, 2), "MB")