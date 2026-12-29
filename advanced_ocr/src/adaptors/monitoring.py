import logging
import time

logger = logging.getLogger("ocr")


class MonitoredEngine:
    def __init__(self, engine):
        self.engine = engine

    def extract(self, path):
        nom = type(self.engine).__name__
        debut = time.perf_counter()
        try:
            pages = self.engine.extract(path)
        except Exception as erreur:
            logger.error("ocr_echec moteur=%s type=%s duree=%.2fs",
                         nom, type(erreur).__name__, time.perf_counter() - debut)
            raise
        logger.info("ocr_succes moteur=%s duree=%.2fs pages=%d caracteres=%d",
                    nom, time.perf_counter() - debut, len(pages),
                    sum(len(p.text) for p in pages))
        return pages