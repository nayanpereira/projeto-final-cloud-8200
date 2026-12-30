FROM python:3.11-slim

WORKDIR /app

# Cache de camadas: dependências antes do código
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Usuário não-root
RUN useradd -m -u 10001 appuser

COPY app.py .
COPY resumo_telemetria_8200.json ./resumo_telemetria_8200.json
RUN chown -R appuser:appuser /app

USER appuser
EXPOSE 8080

CMD ["gunicorn", "-b", "0.0.0.0:8080", "app:app"]
