import pytest
from fastapi.testclient import TestClient

import main

client = TestClient(main.app)

PNG = ("folha.png", b"fake-image-bytes", "image/png")

PIMENTA = {"identified": True, "scientific_name": "Capsicum annuum", "genus": "Capsicum", "confidence": 92.0}
TOMATEIRO = {"identified": True, "scientific_name": "Solanum lycopersicum", "genus": "Solanum", "confidence": 88.0}
SAUDAVEL = {"is_healthy": True, "healthy_probability": 90.0, "diseases": []}


@pytest.fixture
def keys(monkeypatch):
    monkeypatch.setattr(main, "PLANTNET_API_KEY", "pn-key")
    monkeypatch.setattr(main, "KINDWISE_API_KEY", "kw-key")


def stub(monkeypatch, name, result=None, error=None):
    """Substitui um service externo; retorna a lista de chamadas recebidas."""
    calls = []

    async def fake(*args):
        calls.append(args)
        if error:
            raise error
        return result

    monkeypatch.setattr(main, name, fake)
    return calls


def test_health_check_returns_ok():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_keys_status_reports_configured_keys(keys):
    response = client.get("/api/keys-status")

    assert response.json() == {"plantnet_configured": True, "kindwise_configured": True}


def test_keys_status_reports_missing_keys(monkeypatch):
    monkeypatch.setattr(main, "PLANTNET_API_KEY", "")
    monkeypatch.setattr(main, "KINDWISE_API_KEY", "")

    response = client.get("/api/keys-status")

    assert response.json() == {"plantnet_configured": False, "kindwise_configured": False}


def test_analyze_rejects_non_image_file(keys):
    response = client.post("/api/analyze", files={"image": ("notas.txt", b"oi", "text/plain")})

    assert response.status_code == 400


def test_analyze_rejects_image_over_10mb(keys, monkeypatch):
    monkeypatch.setattr(main, "MAX_FILE_SIZE", 10)

    response = client.post("/api/analyze", files={"image": ("grande.png", b"x" * 11, "image/png")})

    assert response.status_code == 413
    assert "muito grande" in response.json()["detail"]


def test_size_limit_is_15mb():
    assert main.MAX_FILE_SIZE == 15 * 1024 * 1024


def test_analyze_accepts_image_exactly_at_size_limit(keys, monkeypatch):
    monkeypatch.setattr(main, "MAX_FILE_SIZE", 10)
    stub(monkeypatch, "identify_plant", PIMENTA)
    stub(monkeypatch, "diagnose_disease", SAUDAVEL)

    response = client.post("/api/analyze", files={"image": ("limite.png", b"x" * 10, "image/png")})

    assert response.status_code == 200


def test_analyze_returns_species_and_health_when_both_apis_succeed(keys, monkeypatch):
    stub(monkeypatch, "identify_plant", PIMENTA)
    stub(monkeypatch, "diagnose_disease", SAUDAVEL)

    response = client.post("/api/analyze", files={"image": PNG})

    assert response.status_code == 200
    assert response.json() == {"species": PIMENTA, "health": SAUDAVEL, "errors": None}


def test_analyze_skips_diagnosis_when_species_not_identified(keys, monkeypatch):
    stub(monkeypatch, "identify_plant", {"identified": False})
    kindwise_calls = stub(monkeypatch, "diagnose_disease", SAUDAVEL)

    response = client.post("/api/analyze", files={"image": PNG})

    assert kindwise_calls == []
    assert response.json()["health"]["is_healthy"] is None


def test_analyze_rejects_plant_that_is_not_pepper(keys, monkeypatch):
    stub(monkeypatch, "identify_plant", TOMATEIRO)

    response = client.post("/api/analyze", files={"image": PNG})

    assert response.status_code == 422
    assert "Solanum lycopersicum" in response.json()["detail"]


def test_analyze_does_not_spend_kindwise_credit_on_non_pepper(keys, monkeypatch):
    stub(monkeypatch, "identify_plant", TOMATEIRO)
    kindwise_calls = stub(monkeypatch, "diagnose_disease", SAUDAVEL)

    client.post("/api/analyze", files={"image": PNG})

    assert kindwise_calls == []


def test_analyze_accepts_pepper_found_among_top_4_and_shows_it_as_species(keys, monkeypatch):
    espinafre_primeiro = {
        "identified": True, "scientific_name": "Spinacia oleracea L.", "genus": "Spinacia",
        "family": "Amaranthaceae", "common_names": ["Espinafre"], "confidence": 21.7,
        "top_results": [
            {"scientific_name": "Spinacia oleracea L.", "common_names": ["Espinafre"], "confidence": 21.7},
            {"scientific_name": "Capsicum annuum L.", "common_names": ["Pimentão"], "confidence": 15.2},
        ],
    }
    stub(monkeypatch, "identify_plant", espinafre_primeiro)
    kindwise_calls = stub(monkeypatch, "diagnose_disease", SAUDAVEL)

    response = client.post("/api/analyze", files={"image": PNG})

    species = response.json()["species"]
    assert response.status_code == 200
    assert len(kindwise_calls) == 1
    assert (species["scientific_name"], species["genus"], species["confidence"]) == ("Capsicum annuum L.", "Capsicum", 15.2)
    assert species["common_names"] == ["Pimentão"]


def test_analyze_reports_plantnet_failure_without_crashing(keys, monkeypatch):
    stub(monkeypatch, "identify_plant", error=RuntimeError("timeout"))
    kindwise_calls = stub(monkeypatch, "diagnose_disease", SAUDAVEL)

    response = client.post("/api/analyze", files={"image": PNG})

    assert response.status_code == 200
    assert response.json()["errors"] == {"plantnet": "timeout"}
    assert kindwise_calls == []


def test_analyze_reports_kindwise_failure_but_keeps_species(keys, monkeypatch):
    stub(monkeypatch, "identify_plant", PIMENTA)
    stub(monkeypatch, "diagnose_disease", error=ValueError("Plant.id API 401"))

    body = client.post("/api/analyze", files={"image": PNG}).json()

    assert body["species"] == PIMENTA
    assert body["health"]["is_healthy"] is None
    assert body["health"]["error"] == "Não foi possível fazer o diagnóstico agora. Tente novamente."
    assert body["errors"] == {"kindwise": "Plant.id API 401"}


def test_analyze_without_plantnet_key_does_not_call_any_api(monkeypatch):
    monkeypatch.setattr(main, "PLANTNET_API_KEY", "")
    monkeypatch.setattr(main, "KINDWISE_API_KEY", "kw-key")
    plantnet_calls = stub(monkeypatch, "identify_plant", PIMENTA)
    kindwise_calls = stub(monkeypatch, "diagnose_disease", SAUDAVEL)

    body = client.post("/api/analyze", files={"image": PNG}).json()

    assert plantnet_calls == [] and kindwise_calls == []
    assert body["species"]["identified"] is False


def test_analyze_without_kindwise_key_returns_species_only(monkeypatch):
    monkeypatch.setattr(main, "PLANTNET_API_KEY", "pn-key")
    monkeypatch.setattr(main, "KINDWISE_API_KEY", "")
    stub(monkeypatch, "identify_plant", PIMENTA)

    body = client.post("/api/analyze", files={"image": PNG}).json()

    assert body["species"] == PIMENTA
    assert body["health"]["error"] == "Diagnóstico indisponível: chave do Kindwise não configurada"


@pytest.mark.parametrize("path, key", [
    ("/api/analyze/species-only", "PLANTNET_API_KEY"),
    ("/api/analyze/disease-only", "KINDWISE_API_KEY"),
])
def test_single_api_endpoints_return_503_without_key(monkeypatch, path, key):
    monkeypatch.setattr(main, key, "")

    response = client.post(path, files={"image": PNG})

    assert response.status_code == 503


@pytest.mark.parametrize("path, service", [
    ("/api/analyze/species-only", "identify_plant"),
    ("/api/analyze/disease-only", "diagnose_disease"),
])
def test_single_api_endpoints_return_502_when_api_fails(keys, monkeypatch, path, service):
    stub(monkeypatch, service, error=RuntimeError("boom"))

    response = client.post(path, files={"image": PNG})

    assert response.status_code == 502
