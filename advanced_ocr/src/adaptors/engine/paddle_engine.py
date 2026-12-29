from paddleocr import PaddleOCR

from advanced_ocr.src.domain.ocr import PageText


class PaddleEngine:
    def __init__(self):
        self.pipeline = PaddleOCR(
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            use_textline_orientation=False,
            enable_mkldnn=False,
        )

    def extract(self, path):
        pages = []
        for page in self.pipeline.predict(path):
            scores = page["rec_scores"]
            moyenne = float(sum(scores) / len(scores)) if scores else None
            pages.append(PageText("\n".join(page["rec_texts"]), moyenne))
        return pages