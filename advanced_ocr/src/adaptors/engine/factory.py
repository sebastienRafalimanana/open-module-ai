import os
from importlib import import_module

from advanced_ocr.src.adaptors.monitoring import MonitoredEngine

ENGINES = {
    "glm": ("glm_engine", "GlmEngine"),
    "paddle": ("paddle_engine", "PaddleEngine"),
    "structure": ("pp_structure_engine", "PPStructureEngine"),
    "vl": ("paddle_vl_engine", "PaddleVLEngine"),
    "docling": ("docling_engine", "DoclingEngine")
}


def create_engine(name: str | None = None) -> MonitoredEngine:
    name = name or os.getenv("OCR_ENGINE", "glm")
    if name not in ENGINES:
        raise ValueError(f"Moteur inconnu : {name}. Choix : {', '.join(ENGINES)}")
    module, classe = ENGINES[name]
    engine = getattr(import_module(f"{__package__}.{module}"), classe)
    return MonitoredEngine(engine())