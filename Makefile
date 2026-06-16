# ============================================================================
# SentixPredict — Makefile
# Toutes les commandes de gestion du projet
# ============================================================================

.PHONY: up down build bootstrap init-chroma dvc-repro test logs clean status \
        train-all predict-today shell-backend shell-db

# ── Infrastructure ────────────────────────────────────────────────────────────

up:
	@echo "🚀 Démarrage des services SentixPredict..."
	docker compose up -d
	@echo "✅ Services démarrés. Vérifiez avec : make status"

build:
	@echo "🔨 Build et démarrage des services..."
	docker compose up --build -d
	@echo "✅ Build terminé."

down:
	@echo "⏹  Arrêt des services..."
	docker compose down

# ── Initialisation ────────────────────────────────────────────────────────────

init-chroma:
	@echo "🔮 Initialisation ChromaDB..."
	docker compose exec backend python scripts/init_chroma.py
	@echo "✅ Collection sentix_news_vectors prête"

bootstrap:
	@echo "📦 Bootstrap données historiques 2018-2026..."
	@echo "   → Données de marché (yfinance)..."
	docker compose exec backend python scripts/bootstrap_market_data.py
	@echo "   → Données macro FRED..."
	docker compose exec backend python scripts/bootstrap_fred.py
	@echo "   → News historiques GDELT..."
	docker compose exec backend python scripts/bootstrap_gdelt.py
	@echo "✅ Bootstrap terminé"

# ── Pipeline ML ──────────────────────────────────────────────────────────────

dvc-repro:
	@echo "🔄 Reproduction pipeline DVC..."
	dvc repro
	@echo "✅ Pipeline DVC terminé"

train-all:
	@echo "🧠 Entraînement 5×5×5 = 125 modèles..."
	docker compose exec backend python -m src.models.train
	@echo "✅ Entraînement terminé — voir MLflow sur http://localhost:5000"

predict-today:
	@echo "🔮 Génération des prédictions du jour..."
	docker compose exec backend python -c \
		"from src.models.predict import predict_curve; \
		 import datetime; \
		 from src.config.config import TICKERS; \
		 [print(predict_curve(t, datetime.date.today())) for t in TICKERS]"

# ── Tests ─────────────────────────────────────────────────────────────────────

test:
	@echo "🧪 Lancement des tests..."
	docker compose exec backend pytest tests/ -v --disable-warnings --cov=src \
		--cov-report=term-missing --cov-fail-under=70
	@echo "✅ Tests terminés"

test-unit:
	docker compose exec backend pytest tests/test_data.py tests/test_nlp.py \
		tests/test_features.py tests/test_models.py -v --disable-warnings

test-api:
	docker compose exec backend pytest tests/test_api.py -v --disable-warnings

test-integration:
	docker compose exec backend pytest tests/test_integration.py -v --disable-warnings

# ── Monitoring ────────────────────────────────────────────────────────────────

logs:
	docker compose logs -f backend frontend

logs-all:
	docker compose logs -f

status:
	@echo "📊 État des services SentixPredict :"
	@docker compose ps
	@echo ""
	@echo "🌐 URLs disponibles :"
	@echo "   Dashboard React  → http://localhost"
	@echo "   FastAPI Swagger  → http://localhost:8000/api/docs"
	@echo "   MLflow           → http://localhost:5000"
	@echo "   Airflow          → http://localhost:8080 (admin/admin)"
	@echo "   ChromaDB         → http://localhost:8002"

# ── Maintenance ──────────────────────────────────────────────────────────────

clean:
	@echo "🧹 Nettoyage complet (volumes inclus)..."
	docker compose down -v --remove-orphans
	docker system prune -f
	@echo "✅ Nettoyage terminé"

clean-data:
	@echo "⚠️  Suppression des données (data/raw, data/processed)..."
	rm -rf data/raw/* data/processed/*
	@echo "✅ Données supprimées"

# ── Shells utiles ─────────────────────────────────────────────────────────────

shell-backend:
	docker compose exec backend bash

shell-db:
	docker compose exec postgres psql -U ${POSTGRES_USER} -d ${POSTGRES_DB}

# ── DVC Remote (optionnel) ───────────────────────────────────────────────────

dvc-setup-gdrive:
	@echo "📁 Configuration DVC remote Google Drive..."
	dvc remote add -d gdrive_remote gdrive://your-google-drive-folder-id
	dvc remote modify gdrive_remote gdrive_acknowledge_abuse true
	@echo "✅ Remote DVC configuré. Utilisez : dvc push"

dvc-push:
	@echo "☁️  Push données vers DVC remote..."
	dvc push

dvc-pull:
	@echo "⬇️  Pull données depuis DVC remote..."
	dvc pull
