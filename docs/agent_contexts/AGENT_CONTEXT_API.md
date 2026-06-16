# AGENT_CONTEXT — Agent API
## Module : backend/

> Lis ARCHITECTURE.md en entier avant de commencer.
> Tu n'as le droit de modifier que les fichiers listés dans "Tes fichiers".

---

## Ton rôle

Tu construis le backend FastAPI structuré en routers, schemas Pydantic et services. Tu exposes les prédictions, l'historique, le backtest et la recherche sémantique via ChromaDB. Tu ne fais aucun calcul ML — tu orchestres, mets en cache et exposes.

---

## Tes fichiers

```
backend/app/main.py
backend/app/routers/predictions.py
backend/app/routers/history.py
backend/app/routers/backtest.py
backend/app/routers/health.py
backend/app/routers/news.py             ← NOUVEAU : recherche sémantique ChromaDB
backend/app/schemas/prediction.py
backend/app/schemas/backtest.py
backend/app/schemas/news.py             ← NOUVEAU
backend/app/services/prediction_service.py
backend/app/services/cache_service.py
backend/app/services/news_service.py    ← NOUVEAU : interface ChromaDB
backend/app/middleware/cors.py
backend/Dockerfile
tests/test_api.py
```

---

## Schemas Pydantic — backend/app/schemas/

### prediction.py

```python
from pydantic import BaseModel
from typing import Literal

class ShapFeature(BaseModel):
    feature:    str
    value:      float
    shap_value: float
    pillar:     str    # 'market' | 'fundamental' | 'institutional' | 'sentiment'

class Probabilities(BaseModel):
    bullish:    float
    neutral:    float
    correction: float
    crush:      float

class PillarContribution(BaseModel):
    market:        float
    fundamental:   float
    institutional: float
    sentiment:     float

class ShapExplanation(BaseModel):
    top_features:         list[ShapFeature]
    pillar_contribution:  PillarContribution

class SignalResponse(BaseModel):
    ticker:        str
    date:          str
    signal:        Literal['Bullish', 'Neutral', 'Correction', 'Crush']
    probabilities: Probabilities
    confidence:    float
    shap:          ShapExplanation
    model_version: str
```

### backtest.py

```python
class StrategyResult(BaseModel):
    name:            str
    total_return:    float
    sharpe_ratio:    float
    max_drawdown:    float
    win_rate:        float | None
    n_trades:        int

class AblationResult(BaseModel):
    f1_with_nlp:    float
    f1_without_nlp: float
    lift:           float

class BacktestSummary(BaseModel):
    ticker:     str
    period:     dict
    strategies: list[StrategyResult]
    ablation:   AblationResult
```

### news.py

```python
class NewsArticle(BaseModel):
    article_id:      str
    title:           str
    source:          str
    sentiment_score: float
    date:            str
    ticker_mentions: list[str]

class NewsSearchResponse(BaseModel):
    query:    str
    results:  list[NewsArticle]
    count:    int
```

---

## Endpoints à implémenter

```
GET  /api/health
GET  /api/signal/latest?ticker=QQQ
GET  /api/predict?ticker=QQQ&date=2026-06-07
GET  /api/history?ticker=QQQ&days=30
GET  /api/backtest/summary?ticker=QQQ
GET  /api/news/search?query=fed+rate&n=5     ← NOUVEAU : recherche sémantique
GET  /api/news/latest?ticker=QQQ&days=7      ← NOUVEAU : news récentes par ticker
```

---

## news_service.py — interface ChromaDB

```python
import chromadb

def get_chroma_client() -> chromadb.HttpClient:
    return chromadb.HttpClient(
        host=os.getenv('CHROMA_HOST', 'chromadb'),
        port=int(os.getenv('CHROMA_PORT', '8002'))
    )

def search_similar_news(query: str, n_results: int = 5) -> list[dict]:
    """
    Appelle src/nlp/embeddings.search_similar_news().
    Retourne les n articles les plus proches sémantiquement de la query.
    """

def get_recent_news(ticker: str, days: int = 7) -> list[dict]:
    """
    Filtre dans ChromaDB par metadata.ticker_mentions et metadata.date.
    Retourne les articles récents mentionnant le ticker.
    """
```

---

## Logique de cache obligatoire

```python
async def get_prediction(ticker: str, date: date) -> SignalResponse:
    # 1. Chercher dans PostgreSQL predictions
    cached = await cache_service.get(ticker, date)
    if cached:
        return cached                       # Retour immédiat — zéro appel ML

    # 2. Appeler le pipeline ML uniquement si pas en cache
    from src.models.predict import predict
    result = predict(ticker, date)

    # 3. Sauvegarder en DB
    await cache_service.save(ticker, date, result)
    return result
```

---

## main.py — structure obligatoire

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import predictions, history, backtest, health, news

app = FastAPI(title="SentixPredict API", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://frontend:3000"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(health.router,      prefix="/api")
app.include_router(predictions.router, prefix="/api")
app.include_router(history.router,     prefix="/api")
app.include_router(backtest.router,    prefix="/api")
app.include_router(news.router,        prefix="/api")
```

---

## Dockerfile backend

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

---

## Règles critiques

- Tous les endpoints préfixés `/api/`
- CORS activé pour `localhost:3000` et `frontend:3000`
- 404 si ticker non dans `['QQQ', 'SPY', 'AAPL', 'NVDA', 'MSFT']`
- 503 si modèle MLflow non chargé
- Cache DB obligatoire avant tout appel ML
- Logging via `src/utils/logger.py` sur chaque requête
- Swagger auto-généré sur `/api/docs`

---

## Tests attendus dans tests/test_api.py

```python
def test_health_returns_200()
def test_signal_latest_schema()           # Valide SignalResponse complet
def test_pillar_contribution_present()    # shap.pillar_contribution dans réponse
def test_predict_cache_hit()              # 2ème appel → 0 appel ML
def test_history_max_days()              # /history?days=30 → <= 30 items
def test_unknown_ticker_404()
def test_backtest_ablation_present()      # ablation dans BacktestSummary
def test_news_search_returns_n()          # /news/search retourne n résultats
def test_cors_header_present()
```

---

## Dépendances autorisées

`fastapi`, `uvicorn`, `pydantic`, `sqlalchemy`, `psycopg2`, `chromadb`, `python-dotenv`

---

## Ce que tu ne touches PAS

- `src/` — tu importes uniquement `src.models.predict` et `src.nlp.embeddings`
- `frontend/` — communication HTTP uniquement
- La base de données directement sauf via `cache_service.py`
