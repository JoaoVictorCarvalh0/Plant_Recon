from services.kindwise_service import _parse_kindwise_response


def suggestion(name, probability):
    return {"name": name, "probability": probability, "details": {}}


def test_plant_with_healthy_probability_at_50_percent_is_healthy():
    data = {"result": {"is_healthy": {"probability": 0.5}}}

    assert _parse_kindwise_response(data)["is_healthy"] is True


def test_plant_with_healthy_probability_below_50_percent_is_sick():
    data = {"result": {"is_healthy": {"probability": 0.49}}}

    assert _parse_kindwise_response(data)["is_healthy"] is False


def test_diseases_are_sorted_by_probability_and_capped_at_five():
    probs = [0.1, 0.9, 0.3, 0.7, 0.5, 0.2]
    data = {"result": {"disease": {"suggestions": [suggestion(f"d{p}", p) for p in probs]}}}

    diseases = _parse_kindwise_response(data)["diseases"]

    assert [d["probability"] for d in diseases] == [90.0, 70.0, 50.0, 30.0, 20.0]


def test_missing_details_produce_empty_treatment_lists():
    data = {"result": {"disease": {"suggestions": [suggestion("antracnose", 0.8)]}}}

    disease = _parse_kindwise_response(data)["diseases"][0]

    assert disease["treatment"] == {"biological": [], "chemical": [], "prevention": []}
    assert disease["description"] == ""


def test_empty_response_does_not_crash():
    assert _parse_kindwise_response({}) == {"is_healthy": False, "healthy_probability": 0, "diseases": []}


def test_disease_uses_portuguese_local_name_when_available():
    data = {"result": {"disease": {"suggestions": [
        {"name": "nutrient deficiency", "probability": 0.6, "details": {"local_name": "Deficiência nutricional"}},
        {"name": "Xanthomonas", "probability": 0.3, "details": {}},
    ]}}}

    diseases = _parse_kindwise_response(data)["diseases"]

    assert diseases[0]["local_name"] == "Deficiência nutricional"
    assert diseases[0]["name"] == "nutrient deficiency"  # experimentos e tabelas seguem usando o nome original
    assert diseases[1]["local_name"] == "Xanthomonas"
