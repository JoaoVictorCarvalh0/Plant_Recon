# 🌶️ Olho Verde

App de identificação e diagnóstico de doenças em **pimentas** (gênero *Capsicum*). O usuário fotografa a planta, o app confirma que é uma pimenta, identifica a espécie e aponta possíveis doenças com sugestões de tratamento. Plantas de outros gêneros são recusadas.

Projeto desenvolvido como Trabalho de Conclusão de Curso (TCC).

---

## Como funciona

```
Usuário tira ou escolhe uma foto
              ↓
       Backend (FastAPI)
              ↓
   Pl@ntNet API — identifica a espécie (4 sugestões)
              ↓
   Capsicum entre as 4 primeiras sugestões?
      ├── não → recusa: "A planta parece ser X, não pimenta"
      └── sim → Kindwise API — diagnóstico de sanidade e doenças
              ↓
   App exibe espécie, sanidade e doenças com tratamento
```

- Se a foto não tiver planta (um objeto, por exemplo), o app mostra **"Pimenta não identificada"** e não chama a Kindwise.
- Quando a sugestão de *Capsicum* não é a primeira, ela é mostrada como a espécie identificada.
- Nomes populares (Pl@ntNet) e descrições de doenças (Kindwise) vêm em português. A Kindwise devolve português de Portugal.

---

## Stack

| Camada | Tecnologia |
|---|---|
| Frontend | React Native + Expo SDK 58 |
| Backend | Python 3.12 + FastAPI |
| Identificação de espécie | Pl@ntNet API |
| Diagnóstico de doenças | Kindwise / Plant.id API v3 |
| Câmera / Galeria | expo-camera + expo-image-picker |
| Histórico local | AsyncStorage + expo-file-system |
| Navegação | React Navigation |
| Testes | pytest |

---

## Estrutura do projeto

```
Plant_Recon/
├── backend/
│   ├── main.py                   # FastAPI — endpoints e filtro de pimenta
│   ├── requirements.txt          # dependências Python
│   ├── requirements-dev.txt      # + pytest
│   ├── .env.example              # template das chaves de API
│   ├── test_apis.py              # teste rápido das APIs com uma foto
│   ├── experimento.py            # avaliação em lote (gera CSV)
│   ├── tabelas.py                # tabelas do TCC a partir do CSV
│   ├── services/
│   │   ├── plantnet_service.py   # integração Pl@ntNet
│   │   └── kindwise_service.py   # integração Kindwise/Plant.id
│   ├── tests/                    # testes automatizados (pytest)
│   ├── avaliacao/                # estudo preliminar (17 imagens)
│   └── avaliacao_ampliada/       # estudo ampliado (90 imagens)
└── frontend/
    ├── App.js                    # navegação (abas + pilha)
    ├── config.js                 # endereço do backend ← editar aqui
    ├── screens/
    │   ├── HomeScreen.js         # tela inicial
    │   ├── CameraScreen.js       # câmera
    │   ├── ResultScreen.js       # resultado da análise
    │   └── HistoryScreen.js      # histórico de análises
    ├── components/
    │   └── DiseaseCard.js        # card expansível por doença
    └── services/
        └── historyService.js     # salva o histórico no aparelho
```

---

## Pré-requisitos

- **Python 3.10+**
- **Node.js 18+**
- **Expo Go** atualizado (SDK 58) no celular ([Android](https://play.google.com/store/apps/details?id=host.exp.exponent) / [iOS](https://apps.apple.com/app/expo-go/id982107779))
- Celular e computador na **mesma rede Wi-Fi**

---

## Chaves de API

### Pl@ntNet (identificação de espécie)
1. Crie uma conta em https://my.plantnet.org/
2. Vá em **Account → API Access**
3. Copie a chave gerada

O plano gratuito permite 500 identificações por dia.

### Kindwise / Plant.id (diagnóstico de doenças)
1. Crie uma conta em https://plant.id/
2. No painel (admin.kindwise.com), copie a **API key**

Cada diagnóstico gasta **1 crédito**. Para ver o saldo:

```bash
cd backend
python -c "import httpx; from dotenv import dotenv_values; k=dotenv_values('.env')['KINDWISE_API_KEY']; print(httpx.get('https://plant.id/api/v3/usage_info', headers={'Api-Key': k}).json()['remaining'])"
```

---

## Configuração do backend

```bash
cd backend

# 1. Copie o arquivo de exemplo e preencha suas chaves
cp .env.example .env
```

Edite o arquivo `.env`:
```
PLANTNET_API_KEY=sua_chave_plantnet_aqui
KINDWISE_API_KEY=sua_chave_kindwise_aqui
```

> O `.env` está no `.gitignore` e nunca deve ir para o repositório.

```bash
# 2. Instale as dependências
pip install -r requirements.txt

# 3. Suba o servidor
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

O servidor estará em `http://localhost:8000`, e a documentação interativa (Swagger UI) em `http://localhost:8000/docs`.

> No Windows, se o comando `uvicorn` sozinho não for encontrado, use `python -m uvicorn` como acima.
> O `--reload` reinicia o servidor a cada alteração no código. Em uma apresentação, rode sem ele.

---

## Testes automatizados

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest
```

Os testes não chamam as APIs reais (as respostas são simuladas) e não gastam créditos. Cobrem os endpoints, o filtro de pimenta, o tratamento de erros, a leitura das respostas da Kindwise e do Pl@ntNet e os scripts de avaliação.

---

## Testando as APIs pelo terminal

Com uma foto real (gasta 1 consulta do Pl@ntNet e 1 crédito da Kindwise):

```bash
cd backend
python test_apis.py C:\caminho\para\sua_pimenta.jpg
```

---

## Configuração do frontend

```bash
cd frontend
npm install
```

Edite [config.js](frontend/config.js) e coloque o IP da sua máquina na rede local:

```js
// Descubra seu IP com: ipconfig (Windows) ou ifconfig (Mac/Linux)
const DEVICE_IP = "192.168.10.103";
```

- **Navegador (web):** usa `http://localhost:8000` automaticamente.
- **Celular:** usa `http://<DEVICE_IP>:8000`. O IP muda quando o computador troca de rede; confira antes de usar.
- **Android Emulator:** use `10.0.2.2` como IP.

```bash
npx expo start -c
```

Escaneie o QR code com o **Expo Go** no celular, ou aperte `w` para abrir no navegador.

---

## Fluxo do app

1. **Tela inicial** — escolha entre câmera ou galeria
2. **Câmera** — enquadre a planta no guia e tire a foto
3. **Confirmação** — confirme o envio da imagem
4. **Resultado** — espécie identificada (nomes populares em português), confiança, sanidade e doenças com tratamento
5. **Histórico** — análises anteriores ficam salvas no aparelho

Mensagens de erro em português cobrem: sem conexão com o servidor, servidor demorando, imagem maior que 15 MB, planta que não é pimenta e foto sem planta.

---

## Endpoints da API

| Endpoint | Descrição |
|---|---|
| `POST /api/analyze` | Análise completa (espécie + filtro de pimenta + doenças) |
| `POST /api/analyze/species-only` | Só identificação de espécie (Pl@ntNet) |
| `POST /api/analyze/disease-only` | Só diagnóstico de doenças (Kindwise) |
| `GET /api/keys-status` | Verifica se as chaves estão configuradas |
| `GET /` | Health check |

### `POST /api/analyze`

**Request:** `multipart/form-data` com campo `image` (máximo 15 MB).

| Status | Quando |
|---|---|
| 200 | Análise feita, ou foto sem planta (`species.identified: false`) |
| 400 | O arquivo não é uma imagem |
| 413 | Imagem maior que 15 MB |
| 422 | A planta não é pimenta (nenhum *Capsicum* entre as 4 primeiras sugestões) |

**Response (200):**
```json
{
  "species": {
    "identified": true,
    "scientific_name": "Capsicum chinense Jacq.",
    "common_names": ["Pimenta de-cheiro", "Pimenta biquinho", "Pimenta habanero"],
    "family": "Solanaceae",
    "genus": "Capsicum",
    "confidence": 63.9,
    "top_results": [
      {"scientific_name": "Capsicum chinense Jacq.", "common_names": ["..."], "confidence": 63.9}
    ]
  },
  "health": {
    "is_healthy": false,
    "healthy_probability": 0.5,
    "diseases": [
      {
        "name": "Xanthomonas",
        "local_name": "Xanthomonas",
        "probability": 56.9,
        "description": "Xanthomonas é um grupo de bactérias que causa manchas foliares...",
        "cause": "",
        "treatment": {
          "biological": ["..."],
          "chemical": ["..."],
          "prevention": ["..."]
        }
      }
    ]
  },
  "errors": null
}
```

`name` é o nome original da Kindwise (usado nas tabelas do TCC); `local_name` é o nome em português exibido no app.

---

## Avaliação (TCC)

Os scripts de avaliação rodam as APIs reais em lote e **gastam créditos**. Antes de enviar, o `experimento.py` mostra quantas chamadas vai fazer e pede confirmação; se for interrompido, retoma de onde parou.

```bash
cd backend

# 1. Baixa as 90 imagens do estudo ampliado e grava referencia.csv (sorteio com semente fixa)
python avaliacao_ampliada/baixar_imagens.py

# 2. Roda Pl@ntNet + Kindwise e grava os resultados (até 80 créditos da Kindwise)
python experimento.py avaliacao_ampliada/fotos --rodadas 1 --kindwise --saida avaliacao_ampliada/resultados.csv

# 3. Gera as tabelas (não chama as APIs)
python tabelas.py avaliacao_ampliada/resultados.csv avaliacao_ampliada/referencia.csv
```

As tabelas incluem: acerto de espécie por origem (1ª sugestão e 4 primeiras), filtro de pimenta, matriz de confusão do diagnóstico de sanidade, tempo de resposta e, quando houver mais de uma rodada, estabilidade das respostas.

Critério de sanidade: **sadia** acima de 75%; **indefinida** acima de 50% e até 75%; **doente** até 50% com alguma doença acima de 20%.

Os resultados e os textos do capítulo estão em [RESUMO_ESTUDO_AMPLIADO.md](backend/avaliacao_ampliada/RESUMO_ESTUDO_AMPLIADO.md).

> As imagens (`*.jpg`, `*.png`) não vão para o repositório: as das bases podem ser baixadas de novo com o passo 1, e as fotos próprias do estudo preliminar são de uso pessoal.

---

## Dicas para fotos melhores

- Fotografe sob **luz natural** (evite flash direto)
- Enquadre **folhas com sintomas** visíveis quando suspeitar de doença
- Use a folha **inteira** no quadro para melhor identificação de espécie
- Evite fotos muito escuras ou tremidas
- Distância ideal: **20–40 cm** da planta

---

## Referências

- [Pl@ntNet API Docs](https://my.plantnet.org/doc/getting-started/introduction)
- [Kindwise / Plant.id API](https://documenter.getpostman.com/view/24599534/2s93z5A4v2)
- [PlantVillage Dataset](https://github.com/spMohanty/PlantVillage-Dataset) — Mohanty, Hughes e Salathé (2016)
- [PlantDoc Dataset](https://github.com/pratikkayal/PlantDoc-Dataset) — Singh et al. (2020)
