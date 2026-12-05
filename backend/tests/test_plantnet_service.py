import asyncio

import httpx
import pytest

from services import plantnet_service


def usar_resposta(monkeypatch, status, corpo):
    """Faz o identify_plant receber uma resposta fixa, sem rede."""
    transporte = httpx.MockTransport(lambda request: httpx.Response(status, json=corpo))
    cliente_real = httpx.AsyncClient
    monkeypatch.setattr(plantnet_service.httpx, "AsyncClient",
                        lambda **kw: cliente_real(transport=transporte, **kw))


def test_photo_without_plant_returns_not_identified(monkeypatch):
    usar_resposta(monkeypatch, 404, {"statusCode": 404, "error": "Not Found", "message": "Species not found"})

    result = asyncio.run(plantnet_service.identify_plant(b"x", "saco.jpg", "chave-secreta"))

    assert result["identified"] is False


def test_api_error_message_does_not_leak_api_key(monkeypatch):
    usar_resposta(monkeypatch, 500, {"error": "boom"})

    with pytest.raises(Exception) as erro:
        asyncio.run(plantnet_service.identify_plant(b"x", "folha.jpg", "chave-secreta"))

    assert "chave-secreta" not in str(erro.value)
