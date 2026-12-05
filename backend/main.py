from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

from services.plantnet_service import identify_plant
from services.kindwise_service import diagnose_disease

load_dotenv()

app = FastAPI(title="Olho Verde API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

PLANTNET_API_KEY = os.getenv("PLANTNET_API_KEY", "")
KINDWISE_API_KEY = os.getenv("KINDWISE_API_KEY", "")

MAX_FILE_SIZE = 15 * 1024 * 1024  # 15 MB
PEPPER_GENUS = "Capsicum"
MSG_TAMANHO = "Imagem muito grande (máximo 15 MB). Tire a foto com resolução menor."


def sugestao_pimenta(species: dict) -> dict | None:
    """Primeira sugestão do gênero Capsicum entre as 4 primeiras do PlantNet, ou None."""
    for sugestao in species.get("top_results") or [species]:
        if sugestao.get("scientific_name", "").split(" ")[0] == PEPPER_GENUS:
            return sugestao
    return None


@app.get("/")
def health_check():
    return {"status": "ok", "message": "Olho Verde API is running"}


@app.get("/api/keys-status")
def keys_status():
    return {
        "plantnet_configured": bool(PLANTNET_API_KEY),
        "kindwise_configured": bool(KINDWISE_API_KEY),
    }


@app.post("/api/analyze")
async def analyze_plant(image: UploadFile = File(...)):
    """
    Main endpoint: receives a plant image, runs species ID (PlantNet)
    and disease diagnosis (Kindwise) in sequence, returns combined result.
    """
    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="O arquivo enviado não é uma imagem.")

    image_bytes = await image.read()
    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail=MSG_TAMANHO)

    errors = {}

    # --- PlantNet: species identification ---
    species_result = {}
    if PLANTNET_API_KEY:
        try:
            species_result = await identify_plant(image_bytes, image.filename or "plant.jpg", PLANTNET_API_KEY)
        except Exception as e:
            errors["plantnet"] = str(e)
            species_result = {"identified": False, "error": "Não foi possível identificar a planta agora. Tente novamente."}
    else:
        species_result = {"identified": False, "error": "Identificação indisponível: chave do PlantNet não configurada"}

    # App só atende pimenta: recusa antes de gastar crédito do Kindwise
    if species_result.get("identified"):
        pimenta = sugestao_pimenta(species_result)
        if pimenta is None:
            raise HTTPException(
                status_code=422,
                detail=f"A planta parece ser {species_result.get('scientific_name')}, não pimenta. "
                       "Envie uma foto de pimenta.",
            )
        if pimenta.get("scientific_name") != species_result.get("scientific_name"):
            # Pimenta fora da 1ª posição: mostra a sugestão de Capsicum como espécie
            species_result = {**species_result, **pimenta, "genus": PEPPER_GENUS, "family": "Solanaceae"}

    # --- Kindwise: disease diagnosis (only if species was identified) ---
    disease_result = {}
    if not species_result.get("identified"):
        disease_result = {"is_healthy": None, "error": "Pimenta não identificada — diagnóstico não realizado"}
    elif KINDWISE_API_KEY:
        try:
            disease_result = await diagnose_disease(image_bytes, KINDWISE_API_KEY)
        except Exception as e:
            errors["kindwise"] = str(e)
            disease_result = {"is_healthy": None, "error": "Não foi possível fazer o diagnóstico agora. Tente novamente."}
    else:
        disease_result = {"is_healthy": None, "error": "Diagnóstico indisponível: chave do Kindwise não configurada"}

    return {
        "species": species_result,
        "health": disease_result,
        "errors": errors if errors else None,
    }


@app.post("/api/analyze/species-only")
async def analyze_species_only(image: UploadFile = File(...)):
    """PlantNet only — useful for testing species ID independently."""
    if not PLANTNET_API_KEY:
        raise HTTPException(status_code=503, detail="Chave do PlantNet não configurada")

    image_bytes = await image.read()
    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail=MSG_TAMANHO)
    try:
        result = await identify_plant(image_bytes, image.filename or "plant.jpg", PLANTNET_API_KEY)
        return result
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Erro no PlantNet: {e}")


@app.post("/api/analyze/disease-only")
async def analyze_disease_only(image: UploadFile = File(...)):
    """Kindwise only — useful for testing disease diagnosis independently."""
    if not KINDWISE_API_KEY:
        raise HTTPException(status_code=503, detail="Chave do Kindwise não configurada")

    image_bytes = await image.read()
    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail=MSG_TAMANHO)
    try:
        result = await diagnose_disease(image_bytes, KINDWISE_API_KEY)
        return result
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Erro no Kindwise: {e}")
