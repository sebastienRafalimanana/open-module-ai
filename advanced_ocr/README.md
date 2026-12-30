# Advanced OCR

OCR privé avec plusieurs moteurs, Celery, Redis et une API REST.

## Architecture

    Client -> API Flask -> Redis -> Worker Celery -> DocumentOCR -> moteur

| Dossier | Rôle |
|---|---|
| `advanced_ocr/src/domain` | `PageText` et l'interface `OcrEngine` |
| `advanced_ocr/src/applications` | `DocumentOCR` |
| `advanced_ocr/src/adaptors` | moteurs, monitoring, tâches Celery |
| `advanced_ocr/src/tests` | tests |

## Prérequis

Python 3.13, uv, Docker Compose, et Ollama pour le moteur `glm`.

## Installation

    uv sync
    ollama pull glm-ocr

## Lancement

    docker compose up -d
    OCR_ENGINE=glm uv run celery -A advanced_ocr.src.adaptors.tasks.celery_app worker --pool=solo -l info
    uv run flask --app api run          # autre terminal

## Moteurs (variable OCR_ENGINE)

`glm` (défaut), `paddle`, `structure`, `vl`, `docling`.
Le moteur est choisi au démarrage du worker.

## API

| Méthode | URL | Réponse |
|---|---|---|
| GET | `/health` | 200 (l'API répond ; ne vérifie ni Redis ni le worker) |
| POST | `/api/v1/documents` (champ `file`, 20 Mo max) | 202, `id` et `url` |
| GET | `/api/v1/documents/<id>` | état, puis `pages` si `SUCCESS` |
| DELETE | `/api/v1/documents/<id>` | 204 |

Exemple :

    curl -F "file=@facture.png" http://127.0.0.1:5000/api/v1/documents
    curl http://127.0.0.1:5000/api/v1/documents/<id>

Si la variable `API_KEY` est définie au démarrage, ajoutez `-H "X-API-Key: ..."`.

## Tests

    uv run pytest

Certains tests chargent de vrais modèles et peuvent être lents.

## Logs

`logs/ocr.log` (worker), `logs/test_ocr.log` (tests).

## Limites (développement uniquement)

- Pas de chiffrement ni de comptes utilisateurs.
- Les fichiers restent dans `uploads/` jusqu'au `DELETE`.
- Les résultats expirent dans Redis après 1 h (l'état redevient `PENDING`).
- Un `DELETE` pendant le traitement ne l'interrompt pas forcément.