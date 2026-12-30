from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, RapidOcrOptions
from docling.document_converter import (
    DocumentConverter, ImageFormatOption, PdfFormatOption)

from advanced_ocr.src.domain.ocr import PageText


class DoclingEngine:
    def __init__(self):
        options = PdfPipelineOptions()
        options.ocr_options = RapidOcrOptions(backend="onnxruntime")
        self.converter = DocumentConverter(format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=options),
            InputFormat.IMAGE: ImageFormatOption(pipeline_options=options),
        })

    def extract(self, path: str) -> list[PageText]:
        document = self.converter.convert(path).document
        if not document.pages:
            return [PageText(document.export_to_markdown())]
        return [
            PageText(document.export_to_markdown(page_no=numero))
            for numero in sorted(document.pages)
        ]