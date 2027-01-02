import hmac
import os
import re
import uuid
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Form, HTTPException, UploadFile
from fastapi.security import APIKeyHeader

from advanced_ocr.src.adaptors.engine.factory import ENGINES
from advanced_ocr.src.adaptors.tasks import celery_app, read_document

EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".webp"}
MAX_BYTES = 20 * 1024 * 1024
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_key(recue: Annotated[str | None, Depends(api_key_header)]) -> None:
    cle = os.getenv("API_KEY")
    if cle and not hmac.compare_digest(cle.encode(), (recue or "").encode()):
        raise HTTPException(401, "clé API invalide")


def default_engine() -> str:
    return os.getenv("OCR_ENGINE", "docling")


def create_app(uploads: str = "uploads") -> FastAPI:
    app = FastAPI(title="Advanced OCR", version="1.0.0")
    router = APIRouter(prefix="/api/v1", dependencies=[Depends(verify_key)])
    uploads_path = Path(uploads).resolve()
    uploads_path.mkdir(parents=True, exist_ok=True)

    def retrieve(doc_id: str) -> Path:
        if re.fullmatch(r"[0-9a-f]{32}", doc_id):
            if chemin := next(uploads_path.glob(f"{doc_id}.*"), None):
                return chemin
        raise HTTPException(404, "document introuvable")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @router.get("/engines")
    def engines():
        return {"engines": sorted(ENGINES), "default": default_engine()}

    @router.post("/documents", status_code=202)
    def create(file: UploadFile, engine: Annotated[str | None, Form()] = None):
        extension = Path(file.filename or "").suffix.lower()
        if extension not in EXTENSIONS:
            raise HTTPException(400, "format refusé")
        engine_name = engine or default_engine()
        if engine_name not in ENGINES:
            raise HTTPException(400, f"engine_name undefined, choix : {sorted(ENGINES)}")
        contenu = file.file.read(MAX_BYTES + 1)
        if len(contenu) > MAX_BYTES:
            raise HTTPException(413, "file too large")

        doc_id = uuid.uuid4().hex
        chemin = uploads_path / f"{doc_id}{extension}"
        chemin.write_bytes(contenu)
        try:
            read_document.apply_async([str(chemin), engine_name], task_id=doc_id)
        except Exception as erreur:
            chemin.unlink(missing_ok=True)
            raise HTTPException(503, "Queue unavailable") from erreur
        return {"id": doc_id, "url": f"/api/v1/documents/{doc_id}"}

    @router.get("/documents/{doc_id}")
    def consulter(doc_id: str):
        retrieve(doc_id)
        tache = celery_app.AsyncResult(doc_id)
        reponse = {"id": doc_id, "etat": tache.state}
        if tache.successful():
            reponse["pages"] = tache.result
        return reponse

    @router.delete("/documents/{doc_id}", status_code=204)
    def delete(doc_id: str):
        chemin = retrieve(doc_id)
        tache = celery_app.AsyncResult(doc_id)
        if tache.state in {"PENDING", "STARTED", "RETRY"}:
            tache.revoke()
        tache.forget()
        chemin.unlink(missing_ok=True)

    app.include_router(router)
    return app