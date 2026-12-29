"""Lookalike REST API (contract: docs/openapi.yaml). Run:
uvicorn api.main:create_app --factory --reload
"""
from typing import Optional

from fastapi import APIRouter, FastAPI, File, Form, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api.admin import admin_router
from api.errors import ApiError, install_handlers
from api.repository import Catalog
from api.settings import Settings, load_settings
from api.validation import read_validated_image
from core import MODELS

from fastapi.concurrency import run_in_threadpool
from api.engine_factory import build_engine


def create_app(settings: Optional[Settings] = None, search_engine=None) -> FastAPI:
    settings = settings or load_settings()
    catalog = Catalog(settings.db_path)
    engine = search_engine or build_engine(settings.embeddings_dir, catalog.all_ids())

    app = FastAPI(title="Lookalike API", version="0.1.0")
    app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                       allow_methods=["*"], allow_headers=["*"])
    install_handlers(app)
    app.mount("/images", StaticFiles(directory=settings.images_dir), name="images")
    api = APIRouter(prefix="/api/v1")

    def require_catalog():
        if catalog.count() == 0 or engine.size() == 0:
            raise ApiError(503, "catalog_empty")

    def bad_params(msg: str):
        raise ApiError(422, "validation_error", msg)

    def search_response(results, out=None) -> dict:
        return {"results": results,
                "no_relevant_result": out.no_relevant_result if out else not results,
                "total": len(results),
                "model": out.model if out else None,
                "threshold": out.threshold if out else None}

    @api.get("/health")
    def health():
        return {"status": "ok", "catalog_size": catalog.count()}

    @api.get("/categories")
    def categories():
        return catalog.categories()

    @api.get("/products/suggestions")
    def suggestions(limit: int = Query(24, ge=1, le=48), seed: Optional[int] = None):
        require_catalog()
        return catalog.suggestions(limit, seed)

    @api.get("/products")
    def products(category: Optional[str] = None, min_price: Optional[float] = Query(None, ge=0),
                 max_price: Optional[float] = Query(None, ge=0), brand: Optional[str] = None,
                 in_stock: Optional[bool] = None, page: int = Query(1, ge=1),
                 page_size: int = Query(24, ge=1, le=100)):
        items, total = catalog.page(page, page_size, category=category, min_price=min_price,
                                    max_price=max_price, brand=brand, in_stock=in_stock)
        return {"items": items, "total": total, "page": page, "page_size": page_size}

    @api.get("/products/{id}")
    def product(id: int):
        p = catalog.get(id)
        if p is None:
            raise ApiError(404, "not_found", "Produit introuvable.")
        return p

    @api.get("/search/text")
    def search_text(q: str = Query(..., min_length=1, max_length=200), category: Optional[str] = None,
                    min_price: Optional[float] = Query(None, ge=0), max_price: Optional[float] = Query(None, ge=0),
                    brand: Optional[str] = None, in_stock: Optional[bool] = None,
                    top_k: int = Query(20, ge=1, le=50)):
        if not q.strip():
            bad_params("La recherche ne peut pas être vide.")
        require_catalog()
        ids = catalog.filter_ids(limit=top_k, q=q, category=category, min_price=min_price,
                                 max_price=max_price, brand=brand, in_stock=in_stock)
        results = [{"rank": i, "score": None, "product": p}
                   for i, p in enumerate(catalog.get_by_ids(ids), start=1)]
        return search_response(results)

    @api.post("/search/image")
    async def search_image(image: UploadFile = File(...), q: Optional[str] = Form(None),
                           category: Optional[str] = Form(None), min_price: Optional[float] = Form(None),
                           max_price: Optional[float] = Form(None), brand: Optional[str] = Form(None),
                           in_stock: Optional[bool] = Form(None), top_k: int = Form(20),
                           model: str = Form("mobilenet_v2")):
        if not 1 <= top_k <= 50:
            bad_params("top_k doit être entre 1 et 50.")
        if model not in MODELS:
            bad_params(f"Modèle inconnu : {model}.")
        if q is not None and len(q) > 200:
            bad_params("Le texte est trop long (200 caractères max).")
        if (min_price is not None and min_price < 0) or (max_price is not None and max_price < 0):
            bad_params("Les prix doivent être positifs.")
        require_catalog()
        data = await read_validated_image(image)

        filters = dict(q=q, category=category, min_price=min_price, max_price=max_price,
                       brand=brand, in_stock=in_stock)
        candidates = None
        if any(v not in (None, "", False) for v in filters.values()):
            candidates = catalog.filter_ids(**filters)
            if not candidates:  # filters match nothing: no need to call the engine
                return search_response([])
        try:
            out = await run_in_threadpool(engine.search, data, top_k=top_k, model=model,
                                          candidate_ids=candidates)
        except ValueError:
            raise ApiError(422, "invalid_image")
        by_id = {p["id"]: p for p in catalog.get_by_ids([h.id for h in out.hits])}
        results = [{"rank": i, "score": h.score, "product": by_id[h.id]}
                   for i, h in enumerate((h for h in out.hits if h.id in by_id), start=1)]
        return search_response(results, out)

    api.include_router(admin_router(catalog, engine, settings.images_dir, settings.admin_token))
    app.include_router(api)
    return app