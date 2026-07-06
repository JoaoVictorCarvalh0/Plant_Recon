from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

from services.plantnet_service import identify_plant
from services.kindwise_service import diagnose_disease

load_dotenv()

app = FastAPI(title="Plant Recon API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

PLANTNET_API_KEY = os.getenv("PLANTNET_API_KEY", "")
KINDWISE_API_KEY = os.getenv("KINDWISE_API_KEY", "")

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@app.get("/")
def health_check():
    return {"status": "ok", "message": "Plant Recon API is running"}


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
        raise HTTPException(status_code=400, detail="File must be an image")

    image_bytes = await image.read()
    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Image too large (max 10MB)")

    errors = {}

    # --- PlantNet: species identification ---
    species_result = {}
    if PLANTNET_API_KEY:
        try:
            species_result = await identify_plant(image_bytes, image.filename or "plant.jpg", PLANTNET_API_KEY)
        except Exception as e:
            errors["plantnet"] = str(e)
            species_result = {"identified": False, "error": str(e)}
    else:
        species_result = {"identified": False, "error": "PlantNet API key not configured"}

    # --- Kindwise: disease diagnosis (only if species was identified) ---
    disease_result = {}
    if not species_result.get("identified"):
        disease_result = {"is_healthy": None, "error": "Espécie não identificada — diagnóstico não realizado"}
    elif KINDWISE_API_KEY:
        try:
            disease_result = await diagnose_disease(image_bytes, KINDWISE_API_KEY)
        except Exception as e:
            errors["kindwise"] = str(e)
            disease_result = {"is_healthy": None, "error": str(e)}
    else:
        disease_result = {"is_healthy": None, "error": "Kindwise API key not configured"}

    return {
        "species": species_result,
        "health": disease_result,
        "errors": errors if errors else None,
    }


@app.post("/api/analyze/species-only")
async def analyze_species_only(image: UploadFile = File(...)):
    """PlantNet only — useful for testing species ID independently."""
    if not PLANTNET_API_KEY:
        raise HTTPException(status_code=503, detail="PlantNet API key not configured")

    image_bytes = await image.read()
    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Image too large (max 10MB)")
    try:
        result = await identify_plant(image_bytes, image.filename or "plant.jpg", PLANTNET_API_KEY)
        return result
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"PlantNet API error: {e}")


@app.post("/api/analyze/disease-only")
async def analyze_disease_only(image: UploadFile = File(...)):
    """Kindwise only — useful for testing disease diagnosis independently."""
    if not KINDWISE_API_KEY:
        raise HTTPException(status_code=503, detail="Kindwise API key not configured")

    image_bytes = await image.read()
    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Image too large (max 10MB)")
    try:
        result = await diagnose_disease(image_bytes, KINDWISE_API_KEY)
        return result
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Kindwise API error: {e}")
