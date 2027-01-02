from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from advanced_ocr.src.adaptors.api import app as api


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("API_KEY", raising=False)
    monkeypatch.setattr(api, "read_document", Mock())
    celery = Mock()
    celery.AsyncResult.return_value.state = "PENDING"
    celery.AsyncResult.return_value.successful.return_value = False
    monkeypatch.setattr(api, "celery_app", celery)
    return TestClient(api.create_app(str(tmp_path)))


def envoyer(client, nom):
    return client.post("/api/v1/documents", files={"file": (nom, b"test")})


def test_cycle_de_vie(client):
    creation = envoyer(client, "facture.png")
    assert creation.status_code == 202
    url = creation.json()["url"]
    assert client.get(url).json()["etat"] == "PENDING"
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404


def test_refuse_un_format_inconnu(client):
    assert envoyer(client, "virus.exe").status_code == 400


def test_exige_la_cle_api(client, monkeypatch):
    monkeypatch.setenv("API_KEY", "secret")
    assert envoyer(client, "facture.png").status_code == 401
    assert client.get("/health").status_code == 200