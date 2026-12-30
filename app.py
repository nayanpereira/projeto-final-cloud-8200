import json
from pathlib import Path
from flask import Flask, jsonify, request

app = Flask(__name__)
RESUMO_PATH = Path("resumo_telemetria_8200.json")

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "aluno_id": "aluno-8200",
        "device_id": "sensor-8200"
    }), 200

@app.route("/telemetria/resumo", methods=["GET"])
def telemetria_resumo():
    if not RESUMO_PATH.exists():
        return jsonify({"erro": "Resumo ainda nao processado"}), 404
    dados = json.loads(RESUMO_PATH.read_text(encoding="utf-8"))
    return jsonify(dados), 200

@app.route("/telemetria/validar", methods=["POST"])
def telemetria_validar():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"erro": "Corpo JSON invalido ou ausente"}), 400

    campos_obrigatorios = ("event_id", "device_id", "temperatura_c", "umidade_pct")
    faltantes = [c for c in campos_obrigatorios if c not in payload]
    if faltantes:
        return jsonify({"erro": "Campos obrigatorios ausentes", "faltantes": faltantes}), 400

    temp = payload.get("temperatura_c")
    umid = payload.get("umidade_pct")
    if not isinstance(temp, (int, float)) or not isinstance(umid, (int, float)):
        return jsonify({"erro": "temperatura_c e umidade_pct devem ser numericos"}), 400

    if not (-50 <= temp <= 100) or not (0 <= umid <= 100):
        return jsonify({"erro": "Valores fora da faixa fisica permitida"}), 400

    return jsonify({"status": "valido", "event_id": payload["event_id"]}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
