from app import app

def test_health_200():
    client = app.test_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["aluno_id"] == "aluno-8200"

def test_validar_400_sem_campos():
    client = app.test_client()
    resp = client.post("/telemetria/validar", json={"device_id": "sensor-8200"})
    assert resp.status_code == 400

def test_validar_400_tipo_invalido():
    client = app.test_client()
    resp = client.post("/telemetria/validar", json={
        "event_id": "evt-1",
        "device_id": "sensor-8200",
        "temperatura_c": "ERRO_SENSOR",
        "umidade_pct": None
    })
    assert resp.status_code == 400

def test_validar_200_ok():
    client = app.test_client()
    resp = client.post("/telemetria/validar", json={
        "event_id": "evt-ok-8200",
        "device_id": "sensor-8200",
        "temperatura_c": 26.4,
        "umidade_pct": 58.0
    })
    assert resp.status_code == 200
