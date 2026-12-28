import logging
from pathlib import Path
import pytest

pytest.importorskip("paddleocr")

from advanced_ocr.src.adaptors.monitoring import MonitoredReading
from advanced_ocr.src.applications.document_ocr import DocumentOCR

IMAGE = Path(__file__).parent / "data_test" / "invoice_1.webp"
MOTS_ATTENDUS = ["FACTURE", "TOTAL"]


def test_paddle_lit_mon_image(caplog):
    caplog.set_level(logging.INFO, logger="ocr")
    assert IMAGE.exists(), f"Image introuvable : {IMAGE}"

    resultat = DocumentOCR(str(IMAGE)).read_document()

    texte = " ".join(resultat[0]["rec_texts"])
    print("Texte reconnu :", texte)
    for mot in MOTS_ATTENDUS:
        assert mot.lower() in texte.lower()
        
    print(f"Logs capturés : {caplog.text}")