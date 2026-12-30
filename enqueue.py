import sys
from pathlib import Path

from advanced_ocr.src.adaptors.tasks import read_document

fichiers = [Path(f).resolve() for f in sys.argv[1:]]
manquants = [f.name for f in fichiers if not f.exists()]
if not fichiers or manquants:
    sys.exit(f"Aucun fichier ou fichiers introuvables : {manquants}")

taches = [(f, read_document.delay(str(f))) for f in fichiers]
print(f"{len(taches)} tâches envoyées")

for fichier, tache in taches:
    resultat = tache.get(timeout=3600, propagate=False)
    if tache.failed():
        print(f"ECHEC  {fichier.name} : {type(resultat).__name__}")
    else:
        print(f"OK     {fichier.name} : {len(resultat)} page(s)")