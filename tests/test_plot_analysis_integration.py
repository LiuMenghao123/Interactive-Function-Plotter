import pytest


def test_complete_plotting_flow(client):
    params_response = client.post(
        "/api/params", json={"expressions": ["a*x + 1", "sin(x)"]}
    )
    assert params_response.status_code == 200
    params_data = params_response.get_json()
    assert params_data["ok"] is True
    assert any(item["name"] == "a" for item in params_data["params"])

    plot_response = client.post(
        "/api/plot",
        json={
            "functions": [
                {
                    "expr": "a*x + 1",
                    "name": "linear",
                    "color": "#111111",
                    "visible": True,
                },
                {
                    "expr": "x^2 - 4",
                    "name": "quadratic",
                    "color": "#222222",
                    "visible": True,
                },
            ],
            "xMin": -5,
            "xMax": 5,
            "nPoints": 300,
            "params": {"a": 2},
        },
    )
    assert plot_response.status_code == 200
    plot_data = plot_response.get_json()
    assert plot_data["ok"] is True
    assert len(plot_data["traces"]) >= 2
    assert plot_data["errors"] == []
    assert len(plot_data["traces"][0]["x"]) > 0

    analyze_response = client.post(
        "/api/analyze",
        json={
            "expr": "x^2 - 4",
            "xMin": -5,
            "xMax": 5,
            "nPoints": 1000,
            "showD1": True,
            "showD2": True,
            "showMarkers": True,
            "doIntegral": True,
            "a": -2,
            "b": 2,
        },
    )
    assert analyze_response.status_code == 200
    analyze_data = analyze_response.get_json()
    assert analyze_data["ok"] is True
    assert len(analyze_data["roots"]) >= 2
    assert analyze_data["integral"]["value"] == pytest.approx(
        -32 / 3, rel=1e-2, abs=1e-2
    )
    assert len(analyze_data["traces"]) == 2
    assert len(analyze_data["markerTraces"]) >= 1


def test_analyze_rejects_empty_expression(client):
    response = client.post("/api/analyze", json={"expr": ""})
    assert response.status_code == 400
    data = response.get_json()
    assert data["ok"] is False
    assert data["error"] == "Expression is empty"


def test_plot_handles_division_by_zero_gracefully(client):
    response = client.post(
        "/api/plot",
        json={
            "functions": [
                {
                    "expr": "1/(x-1)",
                    "name": "rational",
                    "color": "#333333",
                    "visible": True,
                }
            ],
            "xMin": -5,
            "xMax": 5,
            "nPoints": 400,
        },
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["ok"] is True
    assert len(data["traces"]) == 1
    assert data["errors"] == []
