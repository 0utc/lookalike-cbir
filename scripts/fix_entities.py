"""Decode HTML entities (e.g. '&eacute;') in product names and brands, in place."""
import html
import os
import sqlite3
from pathlib import Path

DATA = Path(os.environ.get("DATA_DIR", "data"))


def fix_db(db_path: Path) -> int:
    """Return the number of rows changed. Ids are never touched."""
    con = sqlite3.connect(db_path)
    changed = 0
    for pid, name, brand in con.execute("SELECT id, name, brand FROM products").fetchall():
        new_name = html.unescape(name)
        new_brand = html.unescape(brand) if brand else brand
        if (new_name, new_brand) != (name, brand):
            con.execute("UPDATE products SET name=?, brand=? WHERE id=?", (new_name, new_brand, pid))
            changed += 1
    con.commit()
    con.close()
    return changed


if __name__ == "__main__":
    for db in (DATA / "catalog_full.db", DATA / "catalog_tiny.db"):
        if db.exists():
            print(f"{db}: {fix_db(db)} rows fixed")