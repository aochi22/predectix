# ============================================================================
# SentixPredict — Backend Dockerfile
# FastAPI + Pipeline ML + NLP FinBERT
# ============================================================================

FROM python:3.11-slim

# Métadonnées
LABEL project="SentixPredict"
LABEL component="backend"

# Variables d'environnement
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Dépendances système
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    gcc \
    g++ \
    git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Installer les dépendances Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pré-télécharger le modèle FinBERT (évite le téléchargement au runtime)
RUN python -c "from transformers import AutoTokenizer, AutoModelForSequenceClassification; \
    AutoTokenizer.from_pretrained('ProsusAI/finbert'); \
    AutoModelForSequenceClassification.from_pretrained('ProsusAI/finbert')" \
    || echo "FinBERT téléchargement différé au runtime"

# Copier le code
COPY src/ ./src/
COPY backend/ ./backend/
COPY scripts/ ./scripts/

# Créer les dossiers nécessaires
RUN mkdir -p data/raw/market data/raw/macro data/raw/news \
             data/processed/embeddings data/processed/features \
             models reports/plots logs

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=45s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || exit 1

EXPOSE 8000

CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
