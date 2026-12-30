import json, time, uuid, random
from datetime import datetime, timezone

DEVICE_ID = "sensor-8200"

def gerar_evento():
    return {
        "event_id": str(uuid.uuid4()),
        "device_id": DEVICE_ID,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperatura_c": round(random.uniform(18.0, 42.0), 2),
        "umidade_pct": round(random.uniform(30.0, 85.0), 1),
    }

eventos = []
for i in range(5):
    eventos.append(gerar_evento())
    time.sleep(0.1)

# Injeção 1: evento duplicado (mesmo event_id)
eventos.append(dict(eventos[0]))

# Injeção 2: evento inválido
eventos.append({
    "event_id": str(uuid.uuid4()),
    "device_id": DEVICE_ID,
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "temperatura_c": "ERRO_SENSOR",
    "umidade_pct": None,
})

with open("fila_eventos_8200.jsonl", "w", encoding="utf-8") as f:
    for idx, ev in enumerate(eventos, start=1):
        linha = json.dumps(ev, ensure_ascii=False)
        f.write(linha + "\n")
        print(f"[INGESTAO #{idx}] {linha}")
