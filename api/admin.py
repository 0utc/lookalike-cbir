"""Admin routes: create, update and delete products (contract: docs/openapi.yaml)."""
import secrets
import uuid
from io import BytesIO
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, Header, Response, UploadFile
from fastapi.concurrency import run_in_threadpool
from PIL import Image

from api.errors import ApiError
from api.repository import Catalog
from api.validation import read_validated_image

ADMIN_DIR = "admin"  # sub-folder of IMAGES_DIR for uploaded images
EXTENSIONS = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}
MAX_PRICE = 99_999_999.99  # NUMERIC(10,2)
MAX_STOCK = 1_000_000


def save_image(images_dir: Path, data: bytes) -> str:
    """Store validated image bytes under a random name; return the relative path."""
    with Image.open(BytesIO(data)) as im:
        relative = f"{ADMIN_DIR}/{uuid.uuid4().hex}{EXTENSIONS[im.format]}"
    path = images_dir / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return relative


def delete_image(images_dir: Path, relative: str) -> None:
    """Delete an uploaded image. Dataset images are kept: several products may share one."""
    if relative.startswith(ADMIN_DIR + "/"):
        (images_dir / relative).unlink(missing_ok=True)


def admin_router(catalog: Catalog, engine, images_dir: Path, token: str) -> APIRouter:
    images_dir = Path(images_dir)

    def require_token(x_admin_token: Optional[str] = Header(None)):
        # an empty ADMIN_TOKEN disables the admin routes
        if not token or not secrets.compare_digest((x_admin_token or "").encode(), token.encode()):
            raise ApiError(401, "unauthorized")

    router = APIRouter(prefix="/admin/products", dependencies=[Depends(require_token)])

    def check_fields(name, category) -> dict:
        """Turn name and category slug into DB columns (absent values are left out)."""
        fields = {}
        if name is not None:
            if not name.strip():
                raise ApiError(422, "validation_error", "Le nom ne peut pas être vide.")
            fields["name"] = name.strip()
        if category is not None:
            category_id = catalog.category_id(category)
            if category_id is None:
                raise ApiError(422, "validation_error", "Catégorie inconnue.")
            fields["category_id"] = category_id
        return fields

    def create(fields: dict, data: bytes) -> int:
        path = save_image(images_dir, data)
        created = []

        def index(product_id):
            created.append(product_id)
            engine.add_or_update(product_id, data)

        try:
            return catalog.create({**fields, "image_path": path}, index)
        except Exception:
            delete_image(images_dir, path)
            for product_id in created:
                engine.remove(product_id)
            raise

    def update(product_id: int, fields: dict, data: Optional[bytes]) -> None:
        old = catalog.get_image_path(product_id)
        if data is None:
            catalog.update(product_id, fields)
            return
        path = save_image(images_dir, data)
        try:
            catalog.update(product_id, {**fields, "image_path": path},
                           lambda: engine.add_or_update(product_id, data))
        except Exception:
            delete_image(images_dir, path)
            raise
        delete_image(images_dir, old)

    @router.post("", status_code=201)
    async def create_product(
            name: str = Form(...), category: str = Form(...),
            price: float = Form(..., ge=0, le=MAX_PRICE, allow_inf_nan=False),
            image: UploadFile = File(...), brand: Optional[str] = Form(None),
            description: Optional[str] = Form(None),
            stock_quantity: int = Form(0, ge=0, le=MAX_STOCK)):
        fields = check_fields(name, category)
        data = await read_validated_image(image)
        fields.update(price=price, brand=brand, description=description, stock_quantity=stock_quantity)
        product_id = await run_in_threadpool(create, fields, data)
        return catalog.get(product_id)

    @router.put("/{id}")
    async def update_product(
            id: int, name: Optional[str] = Form(None), category: Optional[str] = Form(None),
            price: Optional[float] = Form(None, ge=0, le=MAX_PRICE, allow_inf_nan=False),
            image: Optional[UploadFile] = File(None), brand: Optional[str] = Form(None),
            description: Optional[str] = Form(None),
            stock_quantity: Optional[int] = Form(None, ge=0, le=MAX_STOCK)):
        if catalog.get(id) is None:
            raise ApiError(404, "not_found", "Produit introuvable.")
        fields = check_fields(name, category)
        optional = dict(price=price, brand=brand, description=description, stock_quantity=stock_quantity)
        fields.update({k: v for k, v in optional.items() if v is not None})
        data = await read_validated_image(image) if image else None
        await run_in_threadpool(update, id, fields, data)
        return catalog.get(id)

    @router.delete("/{id}", status_code=204)
    def delete_product(id: int):
        path = catalog.get_image_path(id)
        if path is None:
            raise ApiError(404, "not_found", "Produit introuvable.")
        catalog.delete(id, lambda: engine.remove(id))
        delete_image(images_dir, path)
        return Response(status_code=204)

    return router
