from paddleocr import PPStructureV3

from advanced_ocr.src.domain.ocr import PageText


class PPStructureEngine:
    def __init__(self):
        self.pipeline = PPStructureV3(
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            use_formula_recognition=False,
            enable_mkldnn=False,
        )

    def extract(self, path: str) -> list[PageText]:
        return [
            PageText(page.markdown["markdown_texts"])
            for page in self.pipeline.predict(path)
        ]