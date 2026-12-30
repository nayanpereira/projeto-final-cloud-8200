import json
from datetime import datetime, timezone

FILA = "fila_eventos_8200.jsonl"
DLQ = "dlq_8200.jsonl"
SAIDA_RESUMO = "resumo_telemetria_8200.json"

ids_processados = set()
validos = []
duplicados = 0
invalidos = 0
total_recebido = 0

with open(DLQ, "w", encoding="utf-8") as dlq_file, open(FILA, "r", encoding="utf-8") as f:
    for idx, linha in enumerate(f, start=1):
        total_recebido += 1
        try:
            ev = json.loads(linha)
        except json.JSONDecodeError:
            invalidos += 1
            dlq_file.write(linha)
            print(f"[DLQ #{idx}] JSON malformado isolado.")
            continue

        eid = ev.get("event_id")
        temp = ev.get("temperatura_c")
        umid = ev.get("umidade_pct")

        if (
            not eid
            or not ev.get("device_id")
            or not isinstance(temp, (int, float))
            or not isinstance(umid, (int, float))
        ):
            invalidos += 1
            dlq_file.write(json.dumps({"motivo": "payload_invalido", "evento": ev}, ensure_ascii=False) + "\n")
            print(f"[DLQ #{idx}] Evento INVALIDO isolado -> event_id={eid} | temp={temp} | umid={umid}")
            continue

        if eid in ids_processados:
            duplicados += 1
            print(f"[DUPLICADO #{idx}] Ignorado (idempotencia) -> event_id={eid}")
            continue

        ids_processados.add(eid)
        validos.append(ev)
        print(f"[PROCESSADO #{idx}] OK -> event_id={eid} | temp={temp}C | umid={umid}% (ACK apos processar)")

temps = [e["temperatura_c"] for e in validos]
umids = [e["umidade_pct"] for e in validos]

resumo = {
    "aluno_id": "aluno-8200",
    "device_id": "sensor-8200",
    "processado_em_utc": datetime.now(timezone.utc).isoformat(),
    "total_recebido": total_recebido,
    "validos_processados": len(validos),
    "duplicados_ignorados": duplicados,
    "invalidos_dlq": invalidos,
    "temperatura_media_c": round(sum(temps) / len(temps), 2) if temps else None,
    "temperatura_min_c": min(temps) if temps else None,
    "temperatura_max_c": max(temps) if temps else None,
    "umidade_media_pct": round(sum(umids) / len(umids), 1) if umids else None,
}

with open(SAIDA_RESUMO, "w", encoding="utf-8") as out:
    json.dump(resumo, out, indent=2, ensure_ascii=False)

print("\n[RESUMO FINAL]")
print(json.dumps(resumo, indent=2, ensure_ascii=False))
