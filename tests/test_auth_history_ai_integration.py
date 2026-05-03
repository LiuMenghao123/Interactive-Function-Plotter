from backend.routes import ai


def test_auth_and_cloud_save_load_flow(client):
    register_response = client.post(
        "/api/auth/register",
        json={
            "username": "TestUser_1",
            "password": "StrongPass1!",
            "security_question": "pet",
            "security_answer": "Milo",
        },
    )
    assert register_response.status_code == 200
    assert register_response.get_json()["ok"] is True

    login_response = client.post(
        "/api/auth/login", json={"username": "TestUser_1", "password": "StrongPass1!"}
    )
    assert login_response.status_code == 200
    assert login_response.get_json()["ok"] is True

    save_response = client.post(
        "/api/history/save",
        json={
            "functions": [
                {"expr": "x^2", "color": "#111111", "visible": True},
                {"expr": "sin(x)", "color": "#222222", "visible": False},
            ]
        },
    )
    assert save_response.status_code == 200
    assert save_response.get_json()["ok"] is True

    load_response = client.get("/api/history/load")
    assert load_response.status_code == 200
    load_data = load_response.get_json()
    assert load_data["ok"] is True
    assert len(load_data["functions"]) == 2
    assert load_data["functions"][0]["expr"] == "x^2"


def test_history_requires_login(client):
    save_response = client.post("/api/history/save", json={"functions": []})
    load_response = client.get("/api/history/load")
    assert save_response.status_code == 401
    assert load_response.status_code == 401
    assert save_response.get_json()["error"] == "auth_required"
    assert load_response.get_json()["error"] == "auth_required"


def test_ai_generation_flow_with_mock(client, monkeypatch):
    client.post(
        "/api/auth/register",
        json={
            "username": "AIUser_1",
            "password": "StrongPass1!",
            "security_question": "pet",
            "security_answer": "Milo",
        },
    )
    client.post(
        "/api/auth/login", json={"username": "AIUser_1", "password": "StrongPass1!"}
    )

    monkeypatch.setattr(
        ai,
        "ask_ai_service",
        lambda prompt, image_data=None, is_chat=False: "sin(x) + 1",
    )

    response = client.post("/api/ai-gen", json={"prompt": "generate a sine function"})
    assert response.status_code == 200
    data = response.get_json()
    assert data["ok"] is True
    assert data["expr"] == "sin(x) + 1"


def test_ai_generation_requires_login(client):
    response = client.post("/api/ai-gen", json={"prompt": "generate a sine function"})
    assert response.status_code == 401
    data = response.get_json()
    assert data["ok"] is False
    assert data["error"] == "auth_required"
