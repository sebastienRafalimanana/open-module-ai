from paddleocr import PaddleOCRVL

from advanced_ocr.src.domain.ocr import PageText


class PaddleVLEngine:
    def __init__(self):
        self.pipeline = PaddleOCRVL()

    def extract(self, path):
        return [
            PageText(page.markdown["markdown_texts"])
            for page in self.pipeline.predict(path)
        ]