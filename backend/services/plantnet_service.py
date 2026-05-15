import httpx
import base64
from pathlib import Path


PLANTNET_BASE_URL = "https://my-api.plantnet.org/v2/identify/all"


async def identify_plant(image_bytes: bytes, filename: str, api_key: str) -> dict:
    """
    Sends image to PlantNet API and returns species identification.
    Organs defaults to 'auto' so PlantNet guesses leaf/flower/fruit by itself.
    """
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            PLANTNET_BASE_URL,
            params={"api-key": api_key, "include-related-images": "false"},
            files={"images": (filename, image_bytes, "image/jpeg")},
            data={"organs": ["auto"]},
        )
        response.raise_for_status()
        data = response.json()

    results = data.get("results", [])
    if not results:
        return {"identified": False, "species": None, "common_names": [], "confidence": 0}

    best = results[0]
    species = best.get("species", {})
    score = best.get("score", 0)

    return {
        "identified": True,
        "scientific_name": species.get("scientificName", ""),
        "common_names": species.get("commonNames", []),
        "family": species.get("family", {}).get("scientificName", ""),
        "genus": species.get("genus", {}).get("scientificName", ""),
        "confidence": round(score * 100, 1),
        "top_results": [
            {
                "scientific_name": r.get("species", {}).get("scientificName", ""),
                "common_names": r.get("species", {}).get("commonNames", []),
                "confidence": round(r.get("score", 0) * 100, 1),
            }
            for r in results[:3]
        ],
    }
