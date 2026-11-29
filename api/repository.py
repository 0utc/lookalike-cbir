"""Read access to the catalog DB (SQLAlchemy engine, plain SQL)."""
import random
from collections import defaultdict
from pathlib import Path

from sqlalchemy import bindparam, create_engine, text

SELECT = ("SELECT p.id, p.name, p.brand, p.description, p.price, p.currency, p.stock_quantity, "
          "p.image_path, c.id AS cat_id, c.slug, c.name_en, c.name_fr "
          "FROM products p JOIN categories c ON c.id = p.category_id")


def to_product(r) -> dict:
    return {
        "id": r["id"], "name": r["name"],
        "category": {"id": r["cat_id"], "slug": r["slug"], "name_en": r["name_en"], "name_fr": r["name_fr"]},
        "brand": r["brand"], "description": r["description"],
        "price": float(r["price"]), "currency": r["currency"],
        "stock_quantity": r["stock_quantity"], "in_stock": r["stock_quantity"] > 0,
        "image_url": "/images/" + r["image_path"],
    }


def build_where(q=None, category=None, min_price=None, max_price=None, brand=None, in_stock=None):
    """Return (where_sql, params). Every word of q must appear in name, brand or description."""
    cond, params = [], {}
    for i, word in enumerate((q or "").lower().split()):
        esc = word.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        params[f"w{i}"] = f"%{esc}%"
        cond.append(f"(LOWER(p.name) LIKE :w{i} ESCAPE '\\' OR LOWER(p.brand) LIKE :w{i} ESCAPE '\\' "
                    f"OR LOWER(p.description) LIKE :w{i} ESCAPE '\\')")
    if category:
        cond.append("c.slug = :category"); params["category"] = category
    if min_price is not None:
        cond.append("p.price >= :min_price"); params["min_price"] = min_price
    if max_price is not None:
        cond.append("p.price <= :max_price"); params["max_price"] = max_price
    if brand:
        cond.append("LOWER(p.brand) = LOWER(:brand)"); params["brand"] = brand
    if in_stock:  # False = no filter
        cond.append("p.stock_quantity > 0")
    return (" WHERE " + " AND ".join(cond)) if cond else "", params


class Catalog:
    def __init__(self, db_path):
        self.db = create_engine("sqlite:///" + Path(db_path).as_posix())

    def _rows(self, sql, **params):
        with self.db.connect() as c:
            return c.execute(text(sql), params).mappings().all()

    def count(self) -> int:
        return self._rows("SELECT COUNT(*) AS n FROM products")[0]["n"]

    def all_ids(self) -> list:
        return [r["id"] for r in self._rows("SELECT id FROM products ORDER BY id")]

    def categories(self) -> list:
        return [dict(r) for r in self._rows("SELECT id, slug, name_en, name_fr FROM categories ORDER BY id")]

    def get(self, product_id: int):
        rows = self._rows(SELECT + " WHERE p.id = :id", id=product_id)
        return to_product(rows[0]) if rows else None

    def get_by_ids(self, ids: list) -> list:
        """Products in the same order as ids (unknown ids skipped)."""
        if not ids:
            return []
        stmt = text(SELECT + " WHERE p.id IN :ids").bindparams(bindparam("ids", expanding=True))
        with self.db.connect() as c:
            rows = c.execute(stmt, {"ids": list(ids)}).mappings().all()
        by_id = {r["id"]: to_product(r) for r in rows}
        return [by_id[i] for i in ids if i in by_id]

    def filter_ids(self, limit=None, **filters) -> list:
        where, params = build_where(**filters)
        sql = f"SELECT p.id FROM products p JOIN categories c ON c.id = p.category_id{where} ORDER BY p.id"
        if limit:
            sql += " LIMIT :limit"; params["limit"] = limit
        return [r["id"] for r in self._rows(sql, **params)]

    def page(self, page: int, page_size: int, **filters):
        where, params = build_where(**filters)
        total = self._rows("SELECT COUNT(*) AS n FROM products p JOIN categories c "
                           f"ON c.id = p.category_id{where}", **params)[0]["n"]
        rows = self._rows(SELECT + where + " ORDER BY p.id LIMIT :limit OFFSET :offset",
                          limit=page_size, offset=(page - 1) * page_size, **params)
        return [to_product(r) for r in rows], total

    def suggestions(self, limit: int, seed=None) -> list:
        """Random products, round-robin over categories so several are always present."""
        rng = random.Random(seed)
        by_cat = defaultdict(list)
        for r in self._rows("SELECT id, category_id FROM products ORDER BY id"):
            by_cat[r["category_id"]].append(r["id"])
        for lst in by_cat.values():
            rng.shuffle(lst)
        cats = list(by_cat)
        rng.shuffle(cats)
        picked = []
        while len(picked) < limit and any(by_cat.values()):
            for c in cats:
                if by_cat[c] and len(picked) < limit:
                    picked.append(by_cat[c].pop())
        rng.shuffle(picked)
        return self.get_by_ids(picked)