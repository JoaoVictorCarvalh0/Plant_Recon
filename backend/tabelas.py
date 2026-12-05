"""
Monta a tabela por origem e a matriz de confusão (Tabela 3) a partir do CSV do experimento.

Uso:
    python tabelas.py resultados_avaliacao.csv referencia.csv

referencia.csv precisa das colunas: foto, origem, especie_ref, estado_ref
  - especie_ref aceita sinônimos separados por "|" (ex.: Solanum lycopersicum|Lycopersicon esculentum)
  - estado_ref: "sadia", "com sintomas" ou "não se aplica" (planta que não é pimenta)
Só a rodada 1 de cada foto é considerada.
"""
import csv
import statistics
from decimal import ROUND_HALF_UP, Decimal
import sys

COLUNAS_MATRIZ = ["Sadia", "Indefinida", "Doente", "Fora das categorias", "Sem diagnóstico"]
ESTADOS = ["sadia", "com sintomas"]


def classificar(prob_saudavel: str, prob_doenca: str) -> str:
    if prob_saudavel == "":
        return "Sem diagnóstico"  # app recusou (não é pimenta) ou Kindwise falhou
    sanidade = float(prob_saudavel)
    if sanidade > 75:
        return "Sadia"
    if sanidade > 50:
        return "Indefinida"
    if prob_doenca and float(prob_doenca) > 20:
        return "Doente"
    return "Fora das categorias"


def mesma_especie(retornada: str, referencia: str) -> bool:
    binomio = " ".join(retornada.lower().split()[:2])  # descarta o autor ("Jacq.", "L.")
    return binomio in {r.strip().lower() for r in referencia.split("|")}


def diagnostico_correto(estado_ref: str, classe: str) -> bool:
    return (estado_ref, classe) in {("sadia", "Sadia"), ("com sintomas", "Doente")}


def tabela_origem(resultados: list, referencia: dict) -> dict:
    tabela = {}
    for r in resultados:
        ref = referencia[r["foto"]]
        linha = tabela.setdefault(ref["origem"], {"imagens": 0, "top1": 0, "top4": 0, "diag_ok": 0, "diag_total": 0})
        linha["imagens"] += 1
        linha["top1"] += mesma_especie(r["especie"], ref["especie_ref"])
        linha["top4"] += any(mesma_especie(n, ref["especie_ref"]) for n in r["top4"].split(";") if n)
        if ref["estado_ref"] in ESTADOS:
            linha["diag_total"] += 1
            linha["diag_ok"] += diagnostico_correto(ref["estado_ref"], classificar(r["prob_saudavel"], r["prob_doenca"]))
    return tabela


def matriz_confusao(resultados: list, referencia: dict) -> dict:
    matriz = {e: dict.fromkeys(COLUNAS_MATRIZ + ["Total"], 0) for e in ESTADOS}
    for r in resultados:
        estado = referencia[r["foto"]]["estado_ref"]
        if estado in ESTADOS:
            matriz[estado][classificar(r["prob_saudavel"], r["prob_doenca"])] += 1
            matriz[estado]["Total"] += 1
    return matriz


def resumo_tempos(resultados: list) -> dict:
    plantnet = [float(r["tempo_plantnet_s"]) for r in resultados if r["tempo_plantnet_s"]]
    kindwise = [float(r["tempo_kindwise_s"]) for r in resultados if r["tempo_kindwise_s"]]
    completa = [float(r["tempo_plantnet_s"]) + float(r["tempo_kindwise_s"])
                for r in resultados if r["tempo_plantnet_s"] and r["tempo_kindwise_s"]]
    return {nome: {"n": len(v), "mediana": statistics.median(v), "media": statistics.mean(v),
                   "minimo": min(v), "maximo": max(v)}
            for nome, v in [("PlantNet", plantnet), ("Kindwise", kindwise),
                            ("Análise completa (PlantNet + Kindwise)", completa)] if v}


def repeticao(resultados: list) -> dict:
    por_foto = {}
    for r in resultados:
        por_foto.setdefault(r["foto"], []).append(r)
    rep = {}
    for foto, rs in por_foto.items():
        sanidades = [float(r["prob_saudavel"]) for r in rs if r["prob_saudavel"]]
        confiancas = [float(r["confianca"]) for r in rs]
        rep[foto] = {
            "rodadas": len(rs),
            "especie_estavel": len({r["especie"] for r in rs}) == 1,
            "confianca_amplitude": round(max(confiancas) - min(confiancas), 1),
            "sanidade_amplitude": round(max(sanidades) - min(sanidades), 1) if sanidades else None,
            "classe_estavel": len({classificar(r["prob_saudavel"], r["prob_doenca"]) for r in rs}) == 1,
        }
    return rep


def filtro_pimenta(resultados: list, referencia: dict) -> dict:
    f = {"pimentas_aceitas": 0, "pimentas": 0, "outras_recusadas": 0, "outras": 0}
    for r in resultados:
        aceita = r["e_pimenta"] == "True"
        if referencia[r["foto"]]["estado_ref"] in ESTADOS:
            f["pimentas"] += 1
            f["pimentas_aceitas"] += aceita
        else:
            f["outras"] += 1
            f["outras_recusadas"] += not aceita
    return f


def pct(n: int, total: int) -> str:
    if not total:
        return "—"
    # Decimal evita que 63,75 vire 63,7 por erro de ponto flutuante
    valor = (Decimal(n) * 100 / Decimal(total)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return f"{n}/{total} ({str(valor).replace('.', ',')}%)"


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8", newline="") as f:
        todas = list(csv.DictReader(f))
    resultados = [r for r in todas if r["rodada"] == "1"]
    with open(sys.argv[2], encoding="utf-8", newline="") as f:
        referencia = {r["foto"]: r for r in csv.DictReader(f)}

    faltando = [r["foto"] for r in resultados if r["foto"] not in referencia]
    if faltando:
        sys.exit(f"[ERRO] Fotos sem referência: {faltando}")

    print("Tabela por origem")
    print("Origem | Imagens | Espécie na 1ª sugestão | Espécie entre as 4 primeiras | Diagnóstico correto")
    tabela = tabela_origem(resultados, referencia)
    total = {k: sum(l[k] for l in tabela.values()) for k in ["imagens", "top1", "top4", "diag_ok", "diag_total"]}
    for origem, l in [*tabela.items(), ("Total", total)]:
        print(f"{origem} | {l['imagens']} | {pct(l['top1'], l['imagens'])} | "
              f"{pct(l['top4'], l['imagens'])} | {pct(l['diag_ok'], l['diag_total'])}")

    f = filtro_pimenta(resultados, referencia)
    print(f"\nFiltro de pimenta: pimentas aceitas {pct(f['pimentas_aceitas'], f['pimentas'])}; "
          f"outras plantas recusadas {pct(f['outras_recusadas'], f['outras'])}")

    print("\nTabela 3 (matriz de confusão)")
    print("Estado de referência | " + " | ".join(COLUNAS_MATRIZ) + " | Total")
    for estado, linha in matriz_confusao(resultados, referencia).items():
        print(f"{estado} | " + " | ".join(str(linha[c]) for c in COLUNAS_MATRIZ + ["Total"]))

    print("\nTempo de resposta (s)")
    print("Etapa | n | Mediana | Média | Mínimo | Máximo")
    for etapa, t in resumo_tempos(resultados).items():
        print(f"{etapa} | {t['n']} | {t['mediana']:.2f} | {t['media']:.2f} | {t['minimo']:.2f} | {t['maximo']:.2f}")

    rep = repeticao(todas)
    if any(v["rodadas"] > 1 for v in rep.values()):
        print("\nRepetição (todas as rodadas)")
        print("Foto | Rodadas | Espécie estável | Amplitude confiança (p.p.) | Amplitude sanidade (p.p.) | Classe estável")
        for foto, v in rep.items():
            san = "—" if v["sanidade_amplitude"] is None else v["sanidade_amplitude"]
            print(f"{foto} | {v['rodadas']} | {'sim' if v['especie_estavel'] else 'NÃO'} | "
                  f"{v['confianca_amplitude']} | {san} | {'sim' if v['classe_estavel'] else 'NÃO'}")


if __name__ == "__main__":
    main()
