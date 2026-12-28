from paddleocr import PaddleOCR

class DocumentOCR:
    def __init__(self, document_path: str):
        self.document_path = document_path
        self.pipeline = PaddleOCR(
            use_doc_orientation_classify=False, # Disables document orientation classification model via this parameter
            use_doc_unwarping=False, # Disables text image rectification model via this parameter
            use_textline_orientation=False,
            # enable_mkldnn=False,  # évite le bug oneDNN sur CPU
        )

    def read_document(self):
        result = self.pipeline.predict(self.document_path)
        return result