from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_analyze_and_save_to_db():
    payload = {
        "service_name": "payment-gateway",
        "log_text": "Error: ConnectionTimeoutError while connecting to DB",
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["severity"] == "HIGH"
    assert "id" in data

    history_res = client.get("/api/history?limit=1")
    assert history_res.status_code == 200
    assert history_res.json()["items"][0]["service_name"] == "payment-gateway"

def test_analyze_validation_error():
    response = client.post("/api/analyze", json={"service_name": "api", "log_text": ""})
    assert response.status_code == 422
