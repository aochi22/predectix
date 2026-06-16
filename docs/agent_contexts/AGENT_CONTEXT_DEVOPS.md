# AGENT_CONTEXT — Agent DevOps
## Module : Infrastructure & Orchestration

> Lis ARCHITECTURE.md en entier avant de commencer.
> Tu n'as le droit de modifier que les fichiers listés dans "Tes fichiers".

---

## Ton rôle

Tu construis l'infrastructure complète : Docker Compose 7 services, Nginx, DAG Airflow, DVC, variables d'environnement et Makefile. L'objectif est qu'un tiers puisse lancer tout le projet en une seule commande.

---

## Tes fichiers

```
docker-compose.yml
nginx/nginx.conf
dags/sentixpredict_daily.py
.env.example
.gitignore
requirements.txt
frontend/.env.example
scripts/init_db.sql
scripts/init_chroma.py          ← NOUVEAU : initialisation collection ChromaDB
Makefile
.dvc/                           ← NOUVEAU : configuration DVC
dvc.yaml                        ← NOUVEAU : pipeline DVC reproductible
```

---

## docker-compose.yml — 7 services

```yaml
version: '3.9'

services:

  postgres:
    image: timescale/timescaledb:latest-pg16
    environment:
      POSTGRES_USER:     ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB:       ${POSTGRES_DB}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init_db.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5

  chromadb:
    image: chromadb/chroma:latest
    environment:
      CHROMA_SERVER_HOST: 0.0.0.0
      CHROMA_SERVER_HTTP_PORT: 8002
    volumes:
      - chroma_data:/chroma/chroma
    ports:
      - "8002:8002"
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8002/api/v1/heartbeat"]
      interval: 10s
      timeout: 5s
      retries: 5

  mlflow:
    image: ghcr.io/mlflow/mlflow:latest
    command: >
      mlflow server
      --host 0.0.0.0
      --port 5000
      --backend-store-uri postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@postgres/${POSTGRES_DB}
      --default-artifact-root /mlflow/artifacts
    volumes:
      - mlflow_artifacts:/mlflow/artifacts
    ports:
      - "5000:5000"
    depends_on:
      postgres:
        condition: service_healthy

  airflow:
    image: apache/airflow:2.8.1
    environment:
      AIRFLOW__CORE__EXECUTOR:             LocalExecutor
      AIRFLOW__DATABASE__SQL_ALCHEMY_CONN: postgresql+psycopg2://${POSTGRES_USER}:${POSTGRES_PASSWORD}@postgres/${POSTGRES_DB}
      AIRFLOW__CORE__FERNET_KEY:           ${AIRFLOW_FERNET_KEY}
      AIRFLOW__CORE__LOAD_EXAMPLES:        'false'
    volumes:
      - ./dags:/opt/airflow/dags
      - ./src:/opt/airflow/src
      - airflow_logs:/opt/airflow/logs
    ports:
      - "8080:8080"
    depends_on:
      postgres:
        condition: service_healthy
    command: >
      bash -c "airflow db migrate &&
               airflow users create --username admin --password admin
                 --firstname Admin --lastname User
                 --role Admin --email admin@sentixpredict.local &&
               airflow webserver & airflow scheduler"

  backend:
    build:
      context: .
      dockerfile: backend/Dockerfile
    environment:
      DATABASE_URL:        postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@postgres/${POSTGRES_DB}
      MLFLOW_TRACKING_URI: http://mlflow:5000
      CHROMA_HOST:         chromadb
      CHROMA_PORT:         8002
      FRED_API_KEY:        ${FRED_API_KEY}
      NEWS_API_KEY:        ${NEWS_API_KEY}
      REDDIT_CLIENT_ID:    ${REDDIT_CLIENT_ID}
      REDDIT_CLIENT_SECRET: ${REDDIT_CLIENT_SECRET}
      REDDIT_USER_AGENT:   ${REDDIT_USER_AGENT}
      RANDOM_SEED:         42
    volumes:
      - ./src:/app/src
      - ./backend:/app/backend
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
      chromadb:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    environment:
      VITE_API_URL: http://nginx/api
    ports:
      - "3000:3000"
    depends_on:
      - backend

  nginx:
    image: nginx:alpine
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/conf.d/default.conf
    ports:
      - "80:80"
    depends_on:
      - backend
      - frontend

volumes:
  postgres_data:
  chroma_data:
  mlflow_artifacts:
  airflow_logs:
```

---

## nginx/nginx.conf

```nginx
upstream backend  { server backend:8000; }
upstream frontend { server frontend:3000; }

server {
    listen 80;
    server_name localhost;

    location /api/ {
        proxy_pass       http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api/docs {
        proxy_pass http://backend;
    }

    location / {
        proxy_pass          http://frontend;
        proxy_set_header    Host $host;
        proxy_intercept_errors on;
        error_page 404 =    /index.html;
    }
}
```

---

## dags/sentixpredict_daily.py

```python
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

TICKERS = ['QQQ', 'SPY', 'AAPL', 'NVDA', 'MSFT']

default_args = {
    'owner':            'sentixpredict',
    'retries':          2,
    'retry_delay':      timedelta(minutes=5),
    'email_on_failure': False,
}

with DAG(
    dag_id='sentixpredict_daily',
    default_args=default_args,
    description='Pipeline quotidien SentixPredict — 5 tickers',
    schedule='0 21 * * 1-5',       # 21h UTC = 17h ET, lun-ven
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=['sentixpredict', 'production'],
) as dag:

    collect_market = PythonOperator(
        task_id='collect_market_data',
        python_callable=lambda: __import__(
            'src.data.market_data', fromlist=['fetch_all_tickers']
        ).fetch_all_tickers(),
    )

    collect_news = PythonOperator(
        task_id='collect_news',
        python_callable=lambda: __import__(
            'src.data.rss_fetcher', fromlist=['fetch_rss_feeds']
        ).fetch_rss_feeds(),
    )

    collect_reddit = PythonOperator(
        task_id='collect_reddit',
        python_callable=lambda: [
            __import__('src.data.reddit_client', fromlist=['fetch_wsb_posts'])
            .fetch_wsb_posts(t) for t in TICKERS
        ],
    )

    collect_macro = PythonOperator(
        task_id='collect_macro',
        python_callable=lambda: __import__(
            'src.data.fred_data', fromlist=['fetch_fred_all']
        ).fetch_fred_all(),
    )

    collect_options = PythonOperator(
        task_id='collect_options',
        python_callable=lambda: [
            __import__('src.data.options_data', fromlist=['fetch_options_features'])
            .fetch_options_features(t) for t in TICKERS
        ],
    )

    run_nlp = PythonOperator(
        task_id='run_nlp_sentiment',
        python_callable=lambda: __import__(
            'src.nlp.aggregation', fromlist=['aggregate_daily']
        ).aggregate_daily(),
    )

    store_embeddings = PythonOperator(
        task_id='store_embeddings_chromadb',
        python_callable=lambda: __import__(
            'src.nlp.embeddings', fromlist=['store_embeddings']
        ).store_embeddings(),
    )

    build_features = PythonOperator(
        task_id='build_features',
        python_callable=lambda: [
            __import__('src.features.fusion', fromlist=['build_feature_row'])
            .build_feature_row(t) for t in TICKERS
        ],
    )

    run_prediction = PythonOperator(
        task_id='run_prediction',
        python_callable=lambda: [
            __import__('src.models.predict', fromlist=['predict'])
            .predict(t) for t in TICKERS
        ],
    )

    # Dépendances du pipeline
    [collect_market, collect_news, collect_reddit,
     collect_macro, collect_options] >> run_nlp

    run_nlp >> store_embeddings
    run_nlp >> build_features
    build_features >> run_prediction
```

---

## dvc.yaml — pipeline reproductible

```yaml
stages:
  bootstrap_market:
    cmd: python scripts/bootstrap_market_data.py
    deps:
      - scripts/bootstrap_market_data.py
    outs:
      - data/raw/market/

  bootstrap_fred:
    cmd: python scripts/bootstrap_fred.py
    deps:
      - scripts/bootstrap_fred.py
    outs:
      - data/raw/macro/

  bootstrap_gdelt:
    cmd: python scripts/bootstrap_gdelt.py
    deps:
      - scripts/bootstrap_gdelt.py
    outs:
      - data/raw/news/

  build_features:
    cmd: python -m src.features.fusion
    deps:
      - src/features/
      - data/raw/
    outs:
      - data/processed/features/

  train:
    cmd: python -m src.models.train
    deps:
      - src/models/train.py
      - data/processed/features/
    outs:
      - models/
    metrics:
      - reports/metrics.json
```

---

## scripts/init_chroma.py — NOUVEAU

```python
"""
Script one-shot pour initialiser la collection ChromaDB.
À exécuter après le premier démarrage de ChromaDB.
"""
import chromadb
import os

client = chromadb.HttpClient(
    host=os.getenv('CHROMA_HOST', 'localhost'),
    port=int(os.getenv('CHROMA_PORT', '8002'))
)

collection = client.get_or_create_collection(
    name='financial_news',
    metadata={'hnsw:space': 'cosine'}
)

print(f"✅ Collection 'financial_news' prête — {collection.count()} documents")
```

---

## .env.example

```dotenv
# ── Base de données ─────────────────────────────
POSTGRES_USER=sentix
POSTGRES_PASSWORD=sentix_pwd_change_me
POSTGRES_DB=sentixpredict

# ── Airflow ─────────────────────────────────────
# python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
AIRFLOW_FERNET_KEY=your_fernet_key_here

# ── ChromaDB ────────────────────────────────────
CHROMA_HOST=chromadb
CHROMA_PORT=8002

# ── MLflow ──────────────────────────────────────
MLFLOW_TRACKING_URI=http://mlflow:5000

# ── APIs de données (toutes gratuites) ──────────
FRED_API_KEY=your_fred_key          # https://fred.stlouisfed.org
NEWS_API_KEY=your_newsapi_key       # https://newsapi.org
ALPHA_VANTAGE_KEY=your_av_key       # https://alphavantage.co
TRADIER_TOKEN=your_tradier_token    # https://tradier.com (sandbox gratuit)

# ── Reddit PRAW ─────────────────────────────────
REDDIT_CLIENT_ID=your_reddit_id
REDDIT_CLIENT_SECRET=your_reddit_secret
REDDIT_USER_AGENT=SentixPredict/1.0

# ── Google BigQuery (GDELT bootstrap) ───────────
GOOGLE_APPLICATION_CREDENTIALS=/app/secrets/bigquery_key.json

# ── Reproductibilité ────────────────────────────
RANDOM_SEED=42
```

```dotenv
# frontend/.env.example
VITE_API_URL=http://localhost:8000
```

---

## Makefile — commandes principales

```makefile
.PHONY: up down build bootstrap logs test clean init-chroma dvc-repro

up:
	docker compose up -d

down:
	docker compose down

build:
	docker compose up --build -d

init-chroma:
	docker compose exec backend python scripts/init_chroma.py

bootstrap:
	docker compose exec backend python scripts/bootstrap_market_data.py
	docker compose exec backend python scripts/bootstrap_fred.py
	docker compose exec backend python scripts/bootstrap_gdelt.py

dvc-repro:
	dvc repro

logs:
	docker compose logs -f backend frontend

test:
	docker compose exec backend pytest tests/ -v

clean:
	docker compose down -v --remove-orphans
	docker system prune -f

status:
	docker compose ps
```

---

## .gitignore

```gitignore
# Environnement
.env
*.env
!.env.example
!frontend/.env.example

# Python
__pycache__/
*.py[cod]
.venv/
venv/

# Data — jamais versionné directement (DVC gère ça)
data/raw/
data/processed/
data/final/
*.dvc

# Secrets
secrets/
bigquery_key.json

# MLflow
mlruns/
mlflow_artifacts/

# Node
node_modules/
frontend/dist/

# IDE
.vscode/
.idea/
```

---

## Règles critiques

- `.env` jamais commité — `.gitignore` strict
- `init_db.sql` exécuté automatiquement via `docker-entrypoint-initdb.d/`
- `init_chroma.py` exécuté via `make init-chroma` après le premier démarrage
- Healthchecks sur postgres, chromadb et backend
- `depends_on` avec `condition: service_healthy` — pas de race condition
- Airflow schedule : `0 21 * * 1-5` — jours ouvrés uniquement
- DVC tracks les données, MLflow track les modèles — séparation des responsabilités

---

## Ce que tu ne touches PAS

- `src/`, `backend/`, `frontend/` — structure interne des modules
- Logique ML, NLP ou features
- Code Python des services métier
