from advanced_ocr.src.domain.ocr import OcrEngine, PageText


class DocumentOCR:
    def __init__(self, engine: OcrEngine):
        self.engine = engine

    def read_document(self, path: str) -> list[PageText]:
        return self.engine.extract(path)