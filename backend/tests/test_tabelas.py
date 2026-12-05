import pytest

import tabelas


@pytest.mark.parametrize("sanidade, doenca, esperado", [
    ("90.0", "", "Sadia"),
    ("75.1", "", "Sadia"),
    ("75.0", "", "Indefinida"),
    ("50.1", "", "Indefinida"),
    ("50.0", "30.0", "Doente"),
    ("10.0", "20.1", "Doente"),
    ("10.0", "20.0", "Fora das categorias"),
    ("10.0", "", "Fora das categorias"),
    ("", "", "Sem diagnóstico"),
])
def test_classifica_pelas_faixas_da_tabela_3(sanidade, doenca, esperado):
    assert tabelas.classificar(sanidade, doenca) == esperado


def test_especie_ignora_autor_e_aceita_sinonimos():
    assert tabelas.mesma_especie("Capsicum chinense Jacq.", "Capsicum chinense")
    assert tabelas.mesma_especie("Lycopersicon esculentum Mill.", "Solanum lycopersicum|Lycopersicon esculentum")
    assert not tabelas.mesma_especie("Capsicum annuum L.", "Capsicum chinense")


def test_tabela_por_origem_conta_especie_top1_top4_e_diagnostico():
    ref = {
        "a.jpg": {"origem": "Internet", "especie_ref": "Capsicum annuum", "estado_ref": "sadia"},
        "b.jpg": {"origem": "Internet", "especie_ref": "Capsicum annuum", "estado_ref": "com sintomas"},
        "c.jpg": {"origem": "Internet", "especie_ref": "Solanum lycopersicum", "estado_ref": "não se aplica"},
    }
    res = [
        {"foto": "a.jpg", "especie": "Capsicum annuum L.", "top4": "Capsicum annuum L.", "prob_saudavel": "90.0", "prob_doenca": ""},
        {"foto": "b.jpg", "especie": "Capsicum chinense", "top4": "Capsicum chinense;Capsicum annuum L.", "prob_saudavel": "80.0", "prob_doenca": "5.0"},
        {"foto": "c.jpg", "especie": "Solanum lycopersicum", "top4": "Solanum lycopersicum", "prob_saudavel": "", "prob_doenca": ""},
    ]

    linha = tabelas.tabela_origem(res, ref)["Internet"]

    assert linha == {"imagens": 3, "top1": 2, "top4": 3, "diag_ok": 1, "diag_total": 2}


def test_matriz_conta_apenas_imagens_com_estado_de_referencia():
    ref = {
        "a.jpg": {"origem": "Internet", "especie_ref": "x", "estado_ref": "com sintomas"},
        "c.jpg": {"origem": "Internet", "especie_ref": "x", "estado_ref": "não se aplica"},
    }
    res = [
        {"foto": "a.jpg", "especie": "", "top4": "", "prob_saudavel": "60.0", "prob_doenca": "40.0"},
        {"foto": "c.jpg", "especie": "", "top4": "", "prob_saudavel": "", "prob_doenca": ""},
    ]

    matriz = tabelas.matriz_confusao(res, ref)

    assert matriz["com sintomas"]["Indefinida"] == 1
    assert matriz["com sintomas"]["Total"] == 1
    assert matriz["sadia"]["Total"] == 0


def test_resumo_de_tempo_por_api_e_total():
    res = [
        {"tempo_plantnet_s": "1.0", "tempo_kindwise_s": "2.0"},
        {"tempo_plantnet_s": "3.0", "tempo_kindwise_s": "4.0"},
        {"tempo_plantnet_s": "2.0", "tempo_kindwise_s": ""},  # recusada: não chamou o Kindwise
    ]

    resumo = tabelas.resumo_tempos(res)

    assert resumo["PlantNet"] == {"n": 3, "mediana": 2.0, "media": 2.0, "minimo": 1.0, "maximo": 3.0}
    assert resumo["Kindwise"] == {"n": 2, "mediana": 3.0, "media": 3.0, "minimo": 2.0, "maximo": 4.0}
    assert resumo["Análise completa (PlantNet + Kindwise)"] == {"n": 2, "mediana": 5.0, "media": 5.0, "minimo": 3.0, "maximo": 7.0}


def test_repeticao_detecta_variacao_de_sanidade_e_mudanca_de_classe():
    res = [
        {"foto": "a.jpg", "especie": "Capsicum annuum L.", "confianca": "70.0", "prob_saudavel": "74.0", "prob_doenca": ""},
        {"foto": "a.jpg", "especie": "Capsicum annuum L.", "confianca": "70.0", "prob_saudavel": "76.0", "prob_doenca": ""},
        {"foto": "b.jpg", "especie": "Capsicum annuum L.", "confianca": "50.0", "prob_saudavel": "", "prob_doenca": ""},
        {"foto": "b.jpg", "especie": "Capsicum chinense", "confianca": "48.0", "prob_saudavel": "", "prob_doenca": ""},
    ]

    rep = tabelas.repeticao(res)

    assert rep["a.jpg"] == {"rodadas": 2, "especie_estavel": True, "confianca_amplitude": 0.0,
                            "sanidade_amplitude": 2.0, "classe_estavel": False}
    assert rep["b.jpg"]["especie_estavel"] is False
    assert rep["b.jpg"]["confianca_amplitude"] == 2.0
    assert rep["b.jpg"]["sanidade_amplitude"] is None


def test_filtro_conta_pimentas_aceitas_e_outras_recusadas():
    ref = {
        "p1.jpg": {"estado_ref": "sadia"},
        "p2.jpg": {"estado_ref": "com sintomas"},
        "x.jpg": {"estado_ref": "não se aplica"},
        "y.jpg": {"estado_ref": "não se aplica"},
    }
    res = [
        {"foto": "p1.jpg", "e_pimenta": "True"},
        {"foto": "p2.jpg", "e_pimenta": "False"},  # pimenta recusada por engano
        {"foto": "x.jpg", "e_pimenta": "False"},
        {"foto": "y.jpg", "e_pimenta": "True"},    # outra planta aceita por engano
    ]

    assert tabelas.filtro_pimenta(res, ref) == {"pimentas_aceitas": 1, "pimentas": 2, "outras_recusadas": 1, "outras": 2}


@pytest.mark.parametrize("n, total, esperado", [
    (51, 80, "51/80 (63,8%)"),
    (27, 40, "27/40 (67,5%)"),
    (10, 10, "10/10 (100,0%)"),
    (0, 0, "—"),
])
def test_percentual_com_uma_casa_decimal_e_virgula(n, total, esperado):
    assert tabelas.pct(n, total) == esperado
