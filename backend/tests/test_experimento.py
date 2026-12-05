import asyncio

import pytest

import experimento


def test_resume_skips_photo_rounds_already_in_csv(tmp_path):
    saida = tmp_path / "r.csv"
    saida.write_text(",".join(experimento.COLUNAS) + "\na.jpg,1\na.jpg,2\n", encoding="utf-8")

    assert experimento.ja_feitos(saida) == {("a.jpg", "1"), ("a.jpg", "2")}


def test_non_pepper_never_calls_kindwise(tmp_path, monkeypatch):
    foto = tmp_path / "tomate.jpg"
    foto.write_bytes(b"x")
    kindwise_calls = []

    async def fake_plantnet(*args):
        return {"identified": True, "scientific_name": "Solanum lycopersicum", "genus": "Solanum", "confidence": 80}

    async def fake_kindwise(*args):
        kindwise_calls.append(args)

    monkeypatch.setattr(experimento, "identify_plant", fake_plantnet)
    monkeypatch.setattr(experimento, "diagnose_disease", fake_kindwise)

    linha = asyncio.run(experimento.analisar(foto, True, "pn", "kw"))

    assert kindwise_calls == []
    assert linha["e_pimenta"] is False


def test_pepper_among_top_4_is_sent_to_kindwise(tmp_path, monkeypatch):
    foto = tmp_path / "pimenta.jpg"
    foto.write_bytes(b"x")
    kindwise_calls = []

    async def fake_plantnet(*args):
        return {"identified": True, "scientific_name": "Spinacia oleracea L.", "genus": "Spinacia", "confidence": 21,
                "top_results": [{"scientific_name": "Spinacia oleracea L."}, {"scientific_name": "Capsicum annuum L."}]}

    async def fake_kindwise(*args):
        kindwise_calls.append(args)
        return {"is_healthy": True, "healthy_probability": 90.0, "diseases": []}

    monkeypatch.setattr(experimento, "identify_plant", fake_plantnet)
    monkeypatch.setattr(experimento, "diagnose_disease", fake_kindwise)

    linha = asyncio.run(experimento.analisar(foto, True, "pn", "kw"))

    assert linha["e_pimenta"] is True
    assert len(kindwise_calls) == 1
    assert linha["especie"] == "Spinacia oleracea L."  # avaliação de espécie segue usando a 1ª sugestão


def test_records_top_4_species_suggestions(tmp_path, monkeypatch):
    foto = tmp_path / "pimenta.jpg"
    foto.write_bytes(b"x")
    nomes = ["Capsicum annuum", "Capsicum chinense", "Capsicum baccatum", "Capsicum frutescens"]

    async def fake_plantnet(*args):
        return {"identified": True, "scientific_name": nomes[0], "genus": "Capsicum", "confidence": 70,
                "top_results": [{"scientific_name": n} for n in nomes]}

    monkeypatch.setattr(experimento, "identify_plant", fake_plantnet)

    linha = asyncio.run(experimento.analisar(foto, False, "pn", "kw"))

    assert linha["top4"] == ";".join(nomes)


def test_records_response_time_of_each_api(tmp_path, monkeypatch):
    foto = tmp_path / "pimenta.jpg"
    foto.write_bytes(b"x")

    async def fake_plantnet(*args):
        await asyncio.sleep(0.3)
        return {"identified": True, "scientific_name": "Capsicum chinense", "genus": "Capsicum", "confidence": 64}

    async def fake_kindwise(*args):
        await asyncio.sleep(0.02)
        return {"is_healthy": True, "healthy_probability": 90.0, "diseases": []}

    monkeypatch.setattr(experimento, "identify_plant", fake_plantnet)
    monkeypatch.setattr(experimento, "diagnose_disease", fake_kindwise)

    linha = asyncio.run(experimento.analisar(foto, True, "pn", "kw"))

    assert linha["tempo_plantnet_s"] >= 0.3
    assert 0.02 <= linha["tempo_kindwise_s"] < 0.3  # não pode incluir o tempo do PlantNet


def test_refuses_to_append_to_csv_with_old_columns(tmp_path):
    saida = tmp_path / "r.csv"
    saida.write_text("foto,rodada,especie\na.jpg,1,x\n", encoding="utf-8")

    with pytest.raises(SystemExit):
        experimento.ja_feitos(saida)
