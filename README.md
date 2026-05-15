# 🌿 Plant Recon

App de reconhecimento de espécies e diagnóstico de doenças em plantas, com foco em **pimenta**. O usuário fotografa a planta e a IA identifica a espécie e detecta possíveis doenças com sugestões de tratamento.

---

## Como funciona

```
Usuário tira foto
      ↓
 Backend (FastAPI)
      ↓           ↓
PlantNet API   Kindwise API
(espécie)      (doenças)
      ↓           ↓
 App exibe resultado completo
```

---

## Stack

| Camada | Tecnologia |
|---|---|
| Frontend | React Native + Expo |
| Backend | Python + FastAPI |
| Identificação de espécie | PlantNet API |
| Diagnóstico de doenças | Kindwise / Plant.id API |
| Câmera / Galeria | expo-camera + expo-image-picker |
| Navegação | React Navigation |

---

## Estrutura do projeto

```
Plant_Recon/
├── backend/
│   ├── main.py                   # FastAPI — endpoints da API
│   ├── requirements.txt          # dependências Python
│   ├── test_apis.py              # teste rápido via terminal
│   ├── .env.example              # template das chaves de API
│   └── services/
│       ├── plantnet_service.py   # integração PlantNet
│       └── kindwise_service.py   # integração Kindwise/Plant.id
└── frontend/
    ├── App.js                    # navegação principal
    ├── config.js                 # URL do backend ← editar aqui
    ├── screens/
    │   ├── HomeScreen.js         # tela inicial
    │   ├── CameraScreen.js       # câmera nativa
    │   └── ResultScreen.js       # resultado da análise
    └── components/
        └── DiseaseCard.js        # card expansível por doença
```

---

## Pré-requisitos

- **Python 3.10+**
- **Node.js 18+**
- **Expo Go** instalado no celular ([Android](https://play.google.com/store/apps/details?id=host.exp.exponent) / [iOS](https://apps.apple.com/app/expo-go/id982107779))
- Celular e computador na **mesma rede Wi-Fi**

---

## Chaves de API

Você precisa de duas chaves gratuitas antes de qualquer coisa.

### PlantNet (identificação de espécie)
1. Crie uma conta em https://my.plantnet.org/
2. Vá em **Account → API Access**
3. Copie a chave gerada

### Kindwise / Plant.id (diagnóstico de doenças)
1. Crie uma conta em https://plant.id/
2. No dashboard, copie a **API key**

---

## Configuração do backend

```bash
cd Plant_Recon/backend

# 1. Copie o arquivo de exemplo e preencha suas chaves
cp .env.example .env
```

Edite o arquivo `.env`:
```
PLANTNET_API_KEY=sua_chave_plantnet_aqui
KINDWISE_API_KEY=sua_chave_kindwise_aqui
```

```bash
# 2. Instale as dependências
pip install -r requirements.txt

# 3. Suba o servidor
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

O servidor estará disponível em `http://localhost:8000`.  
Acesse `http://localhost:8000/docs` para ver a documentação interativa (Swagger UI).

---

## Testando as APIs pelo terminal

Antes de abrir o app, você pode testar tudo com uma foto direto no terminal:

```bash
cd Plant_Recon/backend
python test_apis.py C:\caminho\para\sua_pimenta.jpg
```

Saída esperada:
```
[INFO] Imagem carregada: pimenta.jpg (142.3 KB)

==================================================
PLANTNET — Identificação de Espécie
==================================================
  Nome científico : Capsicum annuum
  Nomes comuns    : Bell pepper, Sweet pepper, Pimenta
  Família         : Solanaceae
  Confiança       : 87.4%

  Top 3 resultados:
    1. Capsicum annuum (87.4%)
    2. Capsicum frutescens (8.2%)
    3. Capsicum chinense (3.1%)

==================================================
KINDWISE — Diagnóstico de Doenças
==================================================
  Status     : PROBLEMAS DETECTADOS
  Prob. saúde: 23.5%

  Doenças encontradas:
    • Bacterial spot (71.2%)
      Causa: Xanthomonas campestris
    • Anthracnose (18.4%)
```

---

## Testando via Swagger UI

Com o servidor rodando, acesse `http://localhost:8000/docs` e teste os endpoints:

| Endpoint | Descrição |
|---|---|
| `POST /api/analyze` | Análise completa (espécie + doenças) |
| `POST /api/analyze/species-only` | Só identificação de espécie (PlantNet) |
| `POST /api/analyze/disease-only` | Só diagnóstico de doenças (Kindwise) |
| `GET /api/keys-status` | Verifica se as chaves estão configuradas |

No Swagger, clique em **Try it out** → **Choose File** → selecione a foto da pimenta → **Execute**.

---

## Configuração do frontend

```bash
cd Plant_Recon/frontend
npx expo install
```

Edite [config.js](frontend/config.js) e coloque o IP da sua máquina na rede local:

```js
// Descubra seu IP: ipconfig (Windows) ou ifconfig (Mac/Linux)
export const API_BASE_URL = "http://192.168.1.100:8000";
```

> **Android Emulator:** use `http://10.0.2.2:8000`  
> **iOS Simulator:** use `http://localhost:8000`  
> **Dispositivo físico:** use o IP da sua máquina (ex: `192.168.1.100`)

```bash
npx expo start
```

Escaneie o QR code com o **Expo Go** no celular.

---

## Fluxo do app

1. **Tela inicial** — escolha entre câmera ou galeria
2. **Câmera** — enquadre a planta no guia e tire a foto
3. **Resultado** — veja espécie identificada + barra de confiança + doenças detectadas com tratamentos

---

## Endpoints da API

### `POST /api/analyze`

Recebe uma imagem e retorna identificação de espécie + diagnóstico de doenças.

**Request:** `multipart/form-data` com campo `image`

**Response:**
```json
{
  "species": {
    "identified": true,
    "scientific_name": "Capsicum annuum",
    "common_names": ["Bell pepper", "Sweet pepper"],
    "family": "Solanaceae",
    "genus": "Capsicum",
    "confidence": 87.4,
    "top_results": [...]
  },
  "health": {
    "is_healthy": false,
    "healthy_probability": 23.5,
    "diseases": [
      {
        "name": "Bacterial spot",
        "probability": 71.2,
        "cause": "Xanthomonas campestris",
        "description": "...",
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

---

## Dicas para fotos melhores

- Fotografe sob **luz natural** (evite flash direto)
- Enquadre **folhas com sintomas** visíveis quando suspeitar de doença
- Use a folha **inteira** no frame para melhor identificação de espécie
- Evite fotos muito escuras ou tremidas
- Distância ideal: **20–40 cm** da planta

---

## Referências

- [PlantNet API Docs](https://my.plantnet.org/doc/getting-started/introduction)
- [Kindwise / Plant.id API](https://documenter.getpostman.com/view/24599534/2s93z5A4v2)
- [PlantVillage Dataset](https://github.com/spMohanty/PlantVillage-Dataset)
- [Plant Disease Detection (PyTorch)](https://debuggercafe.com/plantvillage-dataset-disease-recognition-using-pytorch/)
