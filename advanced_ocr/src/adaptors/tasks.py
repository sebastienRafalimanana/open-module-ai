import os
from dataclasses import asdict
from functools import lru_cache

import httpx
from celery import Celery
from celery.signals import worker_init

from advanced_ocr.src.adaptors.engine.factory import create_engine
from advanced_ocr.src.adaptors.logging_config import configure_logging
from advanced_ocr.src.applications.document_ocr import DocumentOCR

URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
celery_app = Celery("ocr", broker=URL, backend=URL)
celery_app.conf.update(
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    result_expires=3600,  # le texte reconnu reste 1 h dans Redis
    broker_transport_options={"visibility_timeout": 3 * 3600},
)


@worker_init.connect
def preparer_logs(**_):
    configure_logging("logs/test_ocr.log")


@lru_cache
def get_engine():
    return create_engine()


@celery_app.task(autoretry_for=(httpx.TransportError,),
                 retry_backoff=True, max_retries=3)
def read_document(chemin: str) -> list[dict]:
    pages = DocumentOCR(get_engine()).read_document(chemin)
    return [asdict(page) for page in pages]