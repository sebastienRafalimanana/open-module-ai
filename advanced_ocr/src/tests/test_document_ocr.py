import logging
from pathlib import Path

from advanced_ocr.src.adaptors.engine.factory import create_engine
from advanced_ocr.src.applications.document_ocr import DocumentOCR

IMAGE = Path(__file__).parent / "data_test" / "invoice_1.webp"
MOTS_ATTENDUS = ["FACTURE", "TOTAL"]


def test_ocr_lit_mon_image(caplog):
    caplog.set_level(logging.INFO, logger="ocr")
    assert IMAGE.exists(), f"Image introuvable : {IMAGE}"

    pages = DocumentOCR(create_engine()).read_document(str(IMAGE))

    texte = " ".join(" ".join(p.text for p in pages).split())
    print("Texte reconnu :", texte)
    assert "ocr_succes" in caplog.text
    for mot in MOTS_ATTENDUS:
        assert mot.lower() in texte.lower()