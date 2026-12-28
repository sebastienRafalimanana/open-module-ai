import logging
import time

logger = logging.getLogger("ocr")


class MonitoredReading:
    def __init__(self, reader):
        self.reader = reader

    def read_document(self):
        debut = time.perf_counter()
        try:
            resultat = self.reader.read_document()
        except Exception as erreur:
            logger.error("ocr_echec type=%s duree=%.2fs",
                         type(erreur).__name__, time.perf_counter() - debut)
            raise

        scores = [s for page in resultat for s in page["rec_scores"]]
        confiance = sum(scores) / len(scores) if scores else 0.0
        logger.info("ocr_succes duree=%.2fs pages=%d lignes=%d confiance=%.3f",
                    time.perf_counter() - debut, len(resultat),
                    len(scores), confiance)
        return resultat