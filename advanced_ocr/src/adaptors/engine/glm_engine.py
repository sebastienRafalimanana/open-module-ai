import base64
import io
from pathlib import Path

import httpx
from PIL import Image

from advanced_ocr.src.domain.ocr import PageText


class GlmEngine:
    def __init__(self, model="glm-ocr", url="http://localhost:11434"):
        self.model, self.url = model, f"{url}/v1/chat/completions"

    def extract(self, path: str) -> list[PageText]:
        return [PageText(self._read(image)) for image in self._images(path)]

    def _images(self, path: str):
        if Path(path).suffix.lower() != ".pdf":
            yield Image.open(path)
            return
        pdf = pdfium.PdfDocument(path)
        try:
            for page in pdf:
                yield page.render(scale=200 / 72).to_pil()  # 200 DPI
        finally:
            pdf.close()

    def _read(self, source) -> str:
        tampon = io.BytesIO()
        source.convert("RGB").save(tampon, format="PNG")
        image = base64.b64encode(tampon.getvalue()).decode()

        reponse = httpx.post(self.url, timeout=600, json={
            "model": self.model,
            "temperature": 0,
            "messages": [{"role": "user", "content": [
                {"type": "image_url",
                 "image_url": {"url": f"data:image/png;base64,{image}"}},
                {"type": "text", "text": "Text Recognition:"},
            ]}],
        })
        reponse.raise_for_status()
        choix = reponse.json()["choices"][0]
        if choix.get("finish_reason") == "length":
            raise RuntimeError("Sortie OCR tronquée")
        return choix["message"]["content"]