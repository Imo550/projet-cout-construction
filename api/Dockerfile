# Image de l'API d'estimation du coût de construction
FROM python:3.12-slim

# libgomp1 : requis par LightGBM / XGBoost (si le modèle en production en utilise un)
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    MLFLOW_DISABLE_TELEMETRY=true \
    DO_NOT_TRACK=1 \
    MODEL_DIR=/app/model

WORKDIR /app
COPY requirements-api.txt .
# requirements-model.txt : versions exactes notées par MLflow à l'entraînement (créé par export_model.py)
COPY model/requirements-model.txt .
RUN pip install --no-cache-dir -r requirements-api.txt -r requirements-model.txt

COPY main.py .
COPY model/ model/

# Sécurité : le service ne tourne pas en root
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
