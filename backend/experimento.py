"""
Experimento de repetição e de condições de foto, gravado em CSV.

Para economizar créditos:
  - Por padrão só chama o PlantNet. O Kindwise só entra com --kindwise.
  - O Kindwise nunca é chamado para planta que não é pimenta.
  - Retoma de onde parou: pares (foto, rodada) que já estão no CSV não são reenviados.
  - Mostra quantas chamadas vai fazer e pede confirmação antes.

Uso:
    python experimento.py pasta_de_fotos --rodadas 3
    python experimento.py pasta_de_fotos --rodadas 3 --kindwise

Dica para o teste de condições: nomeie as fotos pela condição,
ex.: pimenta1_sol_perto.jpg, pimenta1_sombra_longe.jpg.
"""
import argparse
import asyncio
import csv
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

from main import sugestao_pimenta
from services.kindwise_service import diagnose_disease
from services.plantnet_service import identify_plant

COLUNAS = ["foto", "rodada", "identificada", "especie", "genero", "confianca", "top4",
           "e_pimenta", "saudavel", "prob_saudavel", "doenca_principal", "prob_doenca", "tempo_plantnet_s", "tempo_kindwise_s", "erro"]


def ja_feitos(saida: Path) -> set:
    if not saida.exists():
        return set()
    with saida.open(encoding="utf-8", newline="") as f:
        leitor = csv.DictReader(f)
        if leitor.fieldnames != COLUNAS:
            sys.exit(f"[ERRO] {saida} tem colunas de uma versão antiga do script. "
                     "Renomeie ou use --saida com outro arquivo.")
        return {(linha["foto"], linha["rodada"]) for linha in leitor}


async def analisar(foto: Path, usar_kindwise: bool, plantnet_key: str, kindwise_key: str) -> dict:
    linha = {}
    imagem = foto.read_bytes()
    inicio = time.perf_counter()
    try:
        especie = await identify_plant(imagem, foto.name, plantnet_key)
    except Exception as e:
        return {"erro": f"PlantNet: {e}"}
    linha["tempo_plantnet_s"] = round(time.perf_counter() - inicio, 3)

    e_pimenta = sugestao_pimenta(especie) is not None  # mesma regra do app
    linha.update(
        identificada=especie["identified"],
        especie=especie.get("scientific_name", ""),
        genero=especie.get("genus", ""),
        confianca=especie.get("confidence", 0),
        top4=";".join(r["scientific_name"] for r in especie.get("top_results", [])[:4]),
        e_pimenta=e_pimenta,
    )

    if usar_kindwise and e_pimenta:
        inicio = time.perf_counter()
        try:
            saude = await diagnose_disease(imagem, kindwise_key)
        except Exception as e:
            return {**linha, "erro": f"Kindwise: {e}"}
        linha["tempo_kindwise_s"] = round(time.perf_counter() - inicio, 3)
        principal = saude["diseases"][0] if saude["diseases"] else {}
        linha.update(
            saudavel=saude["is_healthy"],
            prob_saudavel=saude["healthy_probability"],
            doenca_principal=principal.get("name", ""),
            prob_doenca=principal.get("probability", ""),
        )
    return linha


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pasta", type=Path)
    parser.add_argument("--rodadas", type=int, default=3)
    parser.add_argument("--kindwise", action="store_true", help="também diagnostica doença (gasta crédito Kindwise)")
    parser.add_argument("--saida", type=Path, default=Path("resultados_experimento.csv"))
    args = parser.parse_args()

    load_dotenv()
    plantnet_key = os.getenv("PLANTNET_API_KEY", "")
    kindwise_key = os.getenv("KINDWISE_API_KEY", "")
    if not plantnet_key or (args.kindwise and not kindwise_key):
        sys.exit("[ERRO] Chave de API ausente no .env")

    fotos = sorted(p for p in args.pasta.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})
    feitos = ja_feitos(args.saida)
    pendentes = [(f, r) for f in fotos for r in range(1, args.rodadas + 1) if (f.name, str(r)) not in feitos]
    if not pendentes:
        sys.exit("Nada pendente: tudo já está no CSV.")

    print(f"{len(fotos)} fotos x {args.rodadas} rodadas; {len(pendentes)} pendentes.")
    print(f"Chamadas PlantNet: {len(pendentes)}")
    print(f"Chamadas Kindwise: até {len(pendentes) if args.kindwise else 0} (só para fotos de pimenta)")
    if input("Continuar? [s/N] ").strip().lower() != "s":
        sys.exit("Cancelado.")

    novo = not args.saida.exists()
    with args.saida.open("a", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=COLUNAS)
        if novo:
            escritor.writeheader()
        for foto, rodada in pendentes:
            linha = await analisar(foto, args.kindwise, plantnet_key, kindwise_key)
            escritor.writerow({"foto": foto.name, "rodada": rodada, **linha})
            f.flush()  # grava a cada linha: se cair no meio, os créditos já gastos não se perdem
            print(f"{foto.name} #{rodada}: {linha.get('especie') or linha.get('erro')}")

    print(f"\nResultados em {args.saida}")


if __name__ == "__main__":
    asyncio.run(main())
