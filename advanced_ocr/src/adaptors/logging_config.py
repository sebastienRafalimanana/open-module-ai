import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def configure_logging(path: str = "logs/ocr.log") -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(
        path, maxBytes=5_000_000, backupCount=5, encoding="utf-8"
    )
    handler.setFormatter(logging.Formatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z",
    ))
    logger = logging.getLogger("ocr")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.addHandler(handler)