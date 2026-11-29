"""Errors returned in the openapi `Error` shape: {"error": {code, message, details}}."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

MESSAGES = {
    "invalid_file_type": "Format non pris en charge. Choisissez une image JPEG, PNG ou WebP.",
    "file_too_large": "Image trop lourde. La taille maximale est de 5 Mo.",
    "invalid_image": "Fichier illisible. Ce fichier n'est pas une image valide.",
    "catalog_empty": "Catalogue vide. Aucun produit disponible pour le moment.",
    "not_found": "Ressource introuvable.",
    "validation_error": "Paramètres invalides.",
    "unauthorized": "Jeton administrateur manquant ou incorrect.",
}


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str = None, details: dict = None):
        self.status, self.code, self.details = status, code, details
        self.message = message or MESSAGES[code]


def error_body(code: str, message: str, details=None) -> dict:
    return {"error": {"code": code, "message": message, "details": details}}


def install_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def _api_error(_: Request, exc: ApiError):
        return JSONResponse(error_body(exc.code, exc.message, exc.details), status_code=exc.status)

    @app.exception_handler(RequestValidationError)
    async def _validation(_: Request, exc: RequestValidationError):
        details = {"errors": [{"loc": [str(x) for x in e["loc"]], "msg": e["msg"]} for e in exc.errors()]}
        return JSONResponse(error_body("validation_error", MESSAGES["validation_error"], details),
                            status_code=422)