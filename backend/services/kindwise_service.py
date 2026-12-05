import httpx
import base64


KINDWISE_BASE_URL = "https://plant.id/api/v3/health_assessment"


async def diagnose_disease(image_bytes: bytes, api_key: str) -> dict:
    """
    Sends image to Kindwise (Plant.id) health assessment API v3.
    Returns diseases found with probability and treatment suggestions.
    """
    image_b64 = base64.b64encode(image_bytes).decode("utf-8")

    payload = {
        "images": [f"data:image/jpg;base64,{image_b64}"],
        "health": "all",
        "disease_model": "full",
        "similar_images": True,
        "symptoms": True,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            KINDWISE_BASE_URL,
            params={"details": "local_name,description,treatment,cause", "language": "pt"},
            headers={
                "Api-Key": api_key,
                "Content-Type": "application/json",
            },
            json=payload,
        )

        if not response.is_success:
            # Surface the actual API error message instead of a generic exception.
            try:
                detail = response.json()
            except Exception:
                detail = response.text
            raise ValueError(
                f"Plant.id API {response.status_code}: {detail}"
            )

        data = response.json()

    return _parse_kindwise_response(data)


def _parse_kindwise_response(data: dict) -> dict:
    result = data.get("result", {})
    is_healthy = result.get("is_healthy", {})
    disease_info = result.get("disease", {})

    healthy_probability = is_healthy.get("probability", 0)
    is_plant_healthy = healthy_probability >= 0.5

    diseases = []
    for suggestion in disease_info.get("suggestions", []):
        details = suggestion.get("details", {})
        diseases.append({
            "name": suggestion.get("name", ""),
            "local_name": details.get("local_name") or suggestion.get("name", ""),
            "probability": round(suggestion.get("probability", 0) * 100, 1),
            "description": details.get("description", ""),
            "treatment": {
                "biological": details.get("treatment", {}).get("biological", []),
                "chemical": details.get("treatment", {}).get("chemical", []),
                "prevention": details.get("treatment", {}).get("prevention", []),
            },
            "cause": details.get("cause", ""),
        })

    diseases.sort(key=lambda x: x["probability"], reverse=True)

    return {
        "is_healthy": is_plant_healthy,
        "healthy_probability": round(healthy_probability * 100, 1),
        "diseases": diseases[:5],
    }
