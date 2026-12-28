from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class PageText:
    text: str
    confidence: float | None = None 


class OcrEngine(Protocol):
    def extract(self, path: str) -> list[PageText]: ...