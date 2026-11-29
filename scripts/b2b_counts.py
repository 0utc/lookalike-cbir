"""B2b step 2: usable candidates per category on amazon.com (reads the index only)."""
from b2a_build_tiny import CATEGORIES, load_candidates

cands = load_candidates()
total = 0
print("category: usable candidates")
for slug in CATEGORIES:
    n = len(cands[slug])
    total += n
    print(f"  {slug}: {n}")
print("TOTAL:", total)