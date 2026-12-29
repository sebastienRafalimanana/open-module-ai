import logging
from pathlib import Path
import pytest

pytest.importorskip("paddleocr")

from advanced_ocr.src.adaptors.monitoring import MonitoredReading
from advanced_ocr.src.applications.document_ocr import DocumentOCR
# from advanced_ocr.src.adaptors.engine.paddle_engine import PaddleEngine
# from advanced_ocr.src.adaptors.engine.pp_structure_engine import PPStructureEngine
# from advanced_ocr.src.adaptors.engine.paddle_vl_engine import PaddleVLEngine
from advanced_ocr.src.adaptors.engine.glm_engine import GlmEngine

IMAGE = Path(__file__).parent / "data_test" / "invoice_1.webp"
MOTS_ATTENDUS = ["FACTURE", "TOTAL"]


def test_paddle_lit_mon_image(caplog):
    caplog.set_level(logging.INFO, logger="ocr")
    assert IMAGE.exists(), f"Image introuvable : {IMAGE}"

    document_ocr = DocumentOCR(GlmEngine())
    page_texts = document_ocr.read_document(str(IMAGE))

    texte = " ".join(page_texts[0].text.split())
    print("Texte reconnu :", texte)
    for mot in MOTS_ATTENDUS:
        assert mot.lower() in texte.lower()