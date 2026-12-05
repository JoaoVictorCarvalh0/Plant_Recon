"""
Sorteia e baixa as imagens do conjunto ampliado e grava referencia.csv ANTES de qualquer chamada às APIs.
O rótulo de cada imagem vem da classe da base de origem.

Uso (a partir de backend/):
    python avaliacao_ampliada/baixar_imagens.py
"""
import csv
import random
from pathlib import Path
from urllib.parse import quote

import httpx
from PIL import Image

SEMENTE = 2026
PASTA = Path(__file__).parent
FOTOS = PASTA / "fotos"

PV = ("spMohanty/PlantVillage-Dataset", "raw/color")
PD = ("pratikkayal/PlantDoc-Dataset", "train")

# Imagens já usadas no primeiro estudo: ficam de fora para os conjuntos serem independentes
USADAS = {
    "00100ffa-095e-4881-aebf-61fe5af7226e___JR_HL 7886.JPG", "00208a93-7687-4e8c-b79e-3138687e0f38___JR_HL 7955.JPG",
    "002f87b7-e1a5-49e5-a422-bb423630ded5___JR_HL 8068.JPG", "00726ad4-2569-46ce-9d4e-dbf82b14bd94___JR_HL 8686.JPG",
    "0119205b-cfac-4322-be37-dcc401fcfa11___JR_HL 8527.JPG", "0022d6b7-d47c-4ee2-ae9a-392a53f48647___JR_B.Spot 8964.JPG",
    "006adb74-934f-448f-a14f-62181742127b___JR_B.Spot 3395.JPG", "00f2e69a-1e56-412d-8a79-fdce794a17e4___JR_B.Spot 3132.JPG",
    "01613cd0-d3cd-4e96-945c-a312002037bf___JR_B.Spot 3262.JPG", "0169b9ac-07b9-4be1-8b85-da94481f05a4___NREC_B.Spot 9169.JPG",
}

# (prefixo, base, classe, quantidade, origem, espécie de referência, estado)
GRUPOS = [
    ("pv_sadia", PV, "Pepper,_bell___healthy", 20, "Base pública (laboratório)", "Capsicum annuum", "sadia"),
    ("pv_mancha", PV, "Pepper,_bell___Bacterial_spot", 20, "Base pública (laboratório)", "Capsicum annuum", "com sintomas"),
    ("pd_sadia", PD, "Bell_pepper leaf", 20, "Base pública (ambiente real)", "Capsicum annuum", "sadia"),
    ("pd_mancha", PD, "Bell_pepper leaf spot", 20, "Base pública (ambiente real)", "Capsicum annuum", "com sintomas"),
    ("pd_maca", PD, "Apple leaf", 1, "Base pública (ambiente real)", "Malus domestica|Malus pumila", "não se aplica"),
    ("pd_mirtilo", PD, "Blueberry leaf", 1, "Base pública (ambiente real)", "Vaccinium corymbosum|Vaccinium angustifolium", "não se aplica"),
    ("pd_cereja", PD, "Cherry leaf", 1, "Base pública (ambiente real)", "Prunus avium|Prunus cerasus", "não se aplica"),
    ("pd_pessego", PD, "Peach leaf", 1, "Base pública (ambiente real)", "Prunus persica", "não se aplica"),
    ("pd_framboesa", PD, "Raspberry leaf", 1, "Base pública (ambiente real)", "Rubus idaeus", "não se aplica"),
    ("pd_soja", PD, "Soyabean leaf", 1, "Base pública (ambiente real)", "Glycine max", "não se aplica"),
    ("pd_milho", PD, "Corn leaf blight", 1, "Base pública (ambiente real)", "Zea mays", "não se aplica"),
    ("pd_uva", PD, "grape leaf", 1, "Base pública (ambiente real)", "Vitis vinifera", "não se aplica"),
    ("pd_tomate", PD, "Tomato leaf", 1, "Base pública (ambiente real)", "Solanum lycopersicum|Lycopersicon esculentum", "não se aplica"),
    ("pd_batata", PD, "Potato leaf early blight", 1, "Base pública (ambiente real)", "Solanum tuberosum", "não se aplica"),
]

NOME_BASE = {PV: "PlantVillage", PD: "PlantDoc"}


def listar(cliente: httpx.Client, base: tuple, classe: str) -> list:
    repo, raiz = base
    r = cliente.get(f"https://api.github.com/repos/{repo}/contents/{raiz}/{quote(classe)}")
    r.raise_for_status()
    imagens = [x for x in r.json() if x["name"].lower().endswith((".jpg", ".jpeg", ".png"))]
    return sorted((x for x in imagens if x["name"] not in USADAS), key=lambda x: x["name"])


def main():
    FOTOS.mkdir(exist_ok=True)
    rng = random.Random(SEMENTE)
    linhas = []
    with httpx.Client(timeout=60, follow_redirects=True) as cliente:
        for prefixo, base, classe, n, origem, especie, estado in GRUPOS:
            for i, item in enumerate(rng.sample(listar(cliente, base, classe), n), 1):
                ext = Path(item["name"]).suffix.lower()
                nome = f"{prefixo}_{i:02d}{ext}" if n > 1 else f"{prefixo}{ext}"
                # download_url vem com codificação dupla em nomes com % e ?; monta a URL a partir do caminho
                url = f"https://raw.githubusercontent.com/{base[0]}/master/{quote(item['path'])}"
                resposta = cliente.get(url)
                resposta.raise_for_status()
                (FOTOS / nome).write_bytes(resposta.content)
                Image.open(FOTOS / nome).verify()  # falha se não for imagem válida
                linhas.append({
                    "foto": nome, "origem": origem,
                    "fonte": f"{NOME_BASE[base]} (github.com/{base[0]}, {base[1]}/{classe}/{item['name']})",
                    "especie_ref": especie, "estado_ref": estado,
                    "origem_rotulo": f"rótulo da base (classe {classe})",
                    "condicao_captura": "folha isolada sobre fundo neutro" if base == PV else "imagem de ambiente real coletada da internet",
                })
                print(nome, "<-", item["name"])

    with open(PASTA / "referencia.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)
    print(f"\n{len(linhas)} imagens; referencia.csv gravado.")


if __name__ == "__main__":
    main()
