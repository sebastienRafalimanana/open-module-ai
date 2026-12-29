from docling.document_converter import DocumentConverter

from advanced_ocr.src.domain.ocr import PageText


class DoclingEngine:
    def __init__(self):
        self.converter = DocumentConverter()

    def extract(self, path: str) -> list[PageText]:
        document = self.converter.convert(path).document
        if not document.pages:
            return [PageText(document.export_to_markdown())]
        return [
            PageText(document.export_to_markdown(page_no=numero))
            for numero in sorted(document.pages)
        ]