# GEMINI.md — SentixPredict
## Fichier de contexte automatique — lu à chaque session Gemini CLI

---

## Projet

SentixPredict est un pipeline de prédiction directionnelle des marchés financiers.
Données réelles 2018-2026. Aucune simulation, aucune donnée synthétique.

**Actifs :** QQQ · SPY · AAPL · NVDA · MSFT
**Signal :** Bullish / Neutral / Correction / Crush — courbe J+1 → J+5
**Stack :** Python 3.11 · FastAPI · React 18/TS · PostgreSQL · XGBoost · FinBERT · ChromaDB

---

## Fichiers de référence — lis-les avant de coder

```
ARCHITECTURE.md                              → contrat global, interfaces, schéma DB
SPRINT.md                                    → état d'avancement semaine par semaine
docs/DECISIONS.md                            → décisions prises et pourquoi
docs/agent_contexts/AGENT_CONTEXT_[MODULE].md → contexte par module
```

**Avant toute implémentation :**
1. Lis `ARCHITECTURE.md` en entier
2. Lis `docs/agent_contexts/AGENT_CONTEXT_[MODULE].md` du module concerné
3. Vérifie `docs/DECISIONS.md` pour les décisions récentes

---

## Structure du projet

```
backend/        → FastAPI REST API (:8000)
frontend/       → React 18 + TypeScript + Vite (:3000)
src/data/       → ETL, 5 tickers, 4 sources
src/nlp/        → FinBERT score + embedding 768d
src/features/   → 4 piliers, ~120 features, fusion
src/models/     → 5 modèles indépendants J+1→J+5, backtest, SHAP
nginx/          → Reverse proxy (:80)
dags/           → Airflow DAG quotidien
scripts/        → Bootstrap données + init ChromaDB
tests/          → Unitaires + intégration
docs/           → Documentation, décisions, contextes agents
data/           → raw/ · processed/ · final/ (versionnés par DVC)
models/         → Modèles entraînés (versionnés par DVC)
reports/        → Métriques JSON + plots (MLflow)
```

---

## Règles absolues — ne jamais violer

```python
RANDOM_SEED = 42          # NumPy, Scikit-Learn, XGBoost, PyTorch — partout
TICKERS     = ['QQQ', 'SPY', 'AAPL', 'NVDA', 'MSFT']
HORIZONS    = [1, 2, 3, 4, 5]   # 5 modèles INDÉPENDANTS — jamais séquentiels
```

- **Zéro donnée synthétique** — chaque valeur = observation réelle
- **Texte brut CONSERVÉ** — title + summary + full_text dans news_corpus — jamais purgé
- **StandardScaler fitté sur train uniquement** — jamais sur le test
- **Timestamps UTC** — `published_at < 20:00 UTC` pour appartenir au jour J
- **FRED vintages** — `published_at` réelle, pas la date de valeur
- **Walk-forward uniquement** — cross-validation classique interdite
- **Seuil Crush : 0.35** — pas 0.50
- **TreeSHAP uniquement** — LIME interdit
- **Pas de print()** — utiliser `src/utils/logger.py`
- **Type hints** sur toutes les fonctions publiques Python
- **TypeScript strict** — zéro `any` dans le frontend
- **Zéro logique ML dans backend/** — appels à `src/models/predict.py` uniquement
- **Zéro accès DB dans frontend/** — tout passe par le backend HTTP

---

## Interfaces publiques — ne pas modifier sans validation Tech Lead

```python
# src/data/rss_fetcher.py
def get_news_for_date(date) -> pd.DataFrame
# colonnes : article_uuid, title, summary, full_text, source, url, published_at

# src/nlp/sentiment.py
def process_text_pipeline(articles) -> tuple[list[dict], list[dict]]
# → (news_corpus_rows, chromadb_embeddings) — texte conservé

# src/nlp/aggregation.py
def get_sentiment_features(ticker, date) -> dict
# clés : news_sentiment_mean/max_pos/max_neg/std/lag1/count, fear_index,
#        reddit_post_mean/comm_mean/positivity_ratio/mention_count,
#        fear_greed_index, aaii_bullish/bearish, google_trends

# src/features/fusion.py
def get_feature_matrix(ticker, start, end, horizon) -> pd.DataFrame
# ~120 colonnes, aucun NaN, normalisation NON appliquée

# src/models/predict.py
def predict_curve(ticker, date) -> dict
# clés : ticker, date, curve[5], model_versions
```

---

## Endpoints API

```
GET  /api/health
GET  /api/signal?ticker=QQQ&date=YYYY-MM-DD         ← courbe J+1→J+5
GET  /api/explain?ticker=QQQ&date=YYYY-MM-DD&horizon=3  ← SHAP + articles sources
GET  /api/history?ticker=QQQ&days=30
GET  /api/backtest/summary?ticker=QQQ
GET  /api/news/search?query=fed+rate&n=5
GET  /api/news/latest?ticker=QQQ&days=7
```

---

## Walk-forward officiel (par ticker ET par horizon)

```
Fold 1 : Train 2018-2021 → Test 2022
Fold 2 : Train 2018-2022 → Test 2023
Fold 3 : Train 2018-2023 → Test 2024
Fold 4 : Train 2018-2024 → Test 2025
Fold 5 : Train 2018-2025 → Test 2026 Q1-Q2  ← out-of-sample final
Total  : 5 tickers × 5 horizons × 5 folds = 125 runs MLflow
```

---

## Labels — définition quantitative (par horizon h)

```python
returns_jh = (close[J+h] - close[J]) / close[J]
Bullish    : returns_jh > +0.015
Neutral    : -0.015 <= returns_jh <= +0.015
Correction : -0.04 < returns_jh < -0.015
Crush      : returns_jh <= -0.04
```

---

## ChromaDB — flux complet

```
FinBERT inférence → embedding 768d → ChromaDB (sentix_news_vectors)
                    metadata : {article_uuid, date, source, sentiment_score, ticker_mentions}

/api/explain → TreeSHAP → ChromaDB.query() → article_uuid[]
             → SELECT * FROM news_corpus WHERE article_uuid IN (...)
             → supporting_articles JSON avec title + summary + url
```

---

## DVC pipeline

```
data/raw/news/       ← versionnés (textes bruts conservés)
data/raw/market/     ← versionnés
data/raw/macro/      ← versionnés
data/processed/embeddings/  ← versionnés (embeddings 768d)
data/processed/features/    ← versionnés (features ~120 vars)
models/              ← versionnés (modèles entraînés)
reports/metrics.json ← métriques trackées DVC
```

---

## Services Docker (7 services)

```
postgres   :5432   PostgreSQL 16 + TimescaleDB
chromadb   :8002   Embeddings vectoriels 768d
mlflow     :5000   Tracking 125 runs
airflow    :8080   DAG quotidien 21h UTC
backend    :8000   FastAPI
frontend   :3000   React 18
nginx      :80     Reverse proxy (/api/* → :8000, /* → :3000)
```

---

## Dépendances par module

| Module | Dépendances autorisées |
|---|---|
| src/data/ | yfinance, fredapi, feedparser, praw, sqlalchemy, pandas, requests |
| src/nlp/ | transformers, torch, chromadb, pandas, numpy, sqlalchemy |
| src/features/ | ta, pandas, numpy, sqlalchemy, scikit-learn |
| src/models/ | xgboost, tensorflow, scikit-learn, shap, mlflow, pandas, imbalanced-learn |
| backend/ | fastapi, uvicorn, pydantic, sqlalchemy, chromadb, python-dotenv |
| frontend/ | react, typescript, axios, recharts, @tanstack/react-query, tailwindcss |

---

## Commandes utiles

```bash
make build          # 7 services Docker
make init-chroma    # Collection sentix_news_vectors
make bootstrap      # Données 2018-2026 (market + FRED + GDELT)
make dvc-repro      # Pipeline DVC reproductible
make test           # pytest tests/
make logs           # Logs backend + frontend
make clean          # Reset complet
make status         # État des services
```

---

*GEMINI.md — SentixPredict MVP v3.1 — Juin 2026*
