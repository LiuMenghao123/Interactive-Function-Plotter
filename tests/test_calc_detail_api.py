def test_calc_detail_returns_steps_for_short_indefinite_integral(client):
    response = client.post("/api/calc", json={"expr": "int x detail"})
    assert response.status_code == 200

    data = response.get_json()
    assert data["ok"] is True
    titles = [step["title"] for step in data["steps"]]
    assert "Set Up the Integral" in titles
    assert "Final Answer" in titles
    assert ("Recognize the Pattern" in titles) or ("Power Rule" in titles)


def test_calc_detail_returns_steps_for_short_definite_integral(client):
    response = client.post("/api/calc", json={"expr": "int x 0 1 detail"})
    assert response.status_code == 200

    data = response.get_json()
    assert data["ok"] is True
    titles = [step["title"] for step in data["steps"]]
    assert "Recognize a Definite Integral" in titles
    assert "Apply the Fundamental Theorem of Calculus" in titles


def test_calc_detail_json_flag_returns_steps_for_logarithm_case(client):
    response = client.post(
        "/api/calc", json={"expr": "integrate(log(x), x)", "detail": True}
    )
    assert response.status_code == 200

    data = response.get_json()
    assert data["ok"] is True
    titles = [step["title"] for step in data["steps"]]
    assert "Use Integration by Parts" in titles
    assert "Final Answer" in titles


def test_calc_detail_supports_unicode_integral_prefix(client):
    response = client.post("/api/calc", json={"expr": "∫ x 0 1 detail"})
    assert response.status_code == 200

    data = response.get_json()
    assert data["ok"] is True
    titles = [step["title"] for step in data["steps"]]
    assert "Recognize a Definite Integral" in titles
