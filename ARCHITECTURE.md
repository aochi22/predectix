# ARCHITECTURE.md — SentixPredict (MVP v3.1)
## Document de référence partagé avec tous les agents IA

> **Ce document est le contrat global du projet.**
> Chaque agent doit le lire intégralement avant d'écrire la moindre ligne de code.
> Aucune interface publique ne peut être modifiée sans validation du Tech Lead.

---

## 1. Principes fondamentaux

SentixPredict est un pipeline de prédiction directionnelle multi-ticker des marchés financiers
par fusion de données multimodales (prix, macro, institutionnel, NLP).

- **Règle absolue : zéro donnée synthétique, zéro simulation.**
- **Règle de reproductibilité :** `RANDOM_SEED = 42` partout (NumPy, Scikit-Learn, XGBoost, PyTorch).
- **Règle anti look-ahead bias :** aucune donnée du futur ne peut alimenter une feature du jour J.
- **Règle de conservation du texte :** le texte brut (title + summary + full_text) est conservé
  dans `news_corpus` pour garantir l'explicabilité et la reproductibilité DVC. Il n'est jamais purgé.
- **Tickers actifs :** `TICKERS = ['QQQ', 'SPY', 'AAPL', 'NVDA', 'MSFT']`
- **Horizons prédictifs :** `HORIZONS = [1, 2, 3, 4, 5]` — 5 modèles indépendants, jamais séquentiels.

---

## 2. Vue d'ensemble de l'architecture

```text
┌─────────────────────────────────────────────────────────────────────┐
│  SOURCES DE DONNÉES RÉELLES (2018-2026)                             │
│  yfinance · FRED vintages · GDELT BigQuery · RSS · NewsAPI          │
│  Reddit PRAW (WSB) · Options/yfinance/Tradier · SEC EDGAR (13F)     │
└────────────────────────────┬────────────────────────────────────────┘
                             │ (Collecte quotidienne — Apache Airflow)
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│  ETL — src/data/                                                    │
│  Collecte · Déduplication · Horodatage UTC · Validation PostgreSQL  │
└──────────┬──────────────────────────────────────────────────────────┘
           │
    ┌──────┴──────────────────────────┐
    ▼                                 ▼
┌──────────────────────┐   ┌──────────────────────────────────────────┐
│  NLP — src/nlp/      │   │  Features — src/features/                │
│                      │   │                                          │
│  FinBERT inférence   │   │  technical.py    (35 vars — Pilier 1)    │
│  ├── score [-1,+1]   │   │  fundamental.py  (30 vars — Pilier 2)    │
│  │   → news_corpus   │   │  institutional.py(30 vars — Pilier 3)    │
│  │   → sentiment_    │   │  sentiment.py    (25 vars — Pilier 4)    │
│  │     daily         │   └──────────────────┬───────────────────────┘
│  └── embedding 768d  │                      │
│      → ChromaDB      │                      │
└──────────┬───────────┘                      │
           └──────────────────┬───────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│  FUSION — src/features/fusion.py                                    │
│  ~120 features · forward fill macro · zéro NaN · labels J+1→J+5    │
│  → features_daily (Hypertable TimescaleDB)                         │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│  5 MODÈLES INDÉPENDANTS — src/models/train.py                       │
│  XGBoost_Jn + LSTM_Jn → Soft Voting → P_Jn  (n ∈ [1,2,3,4,5])    │
│  Walk-forward 5 folds · 125 runs MLflow · TreeSHAP par pilier       │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│  BACKEND FastAPI (:8000) — backend/                                 │
│  /api/signal · /api/explain · /api/history                          │
│  /api/backtest · /api/news/search · /api/news/latest               │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ JSON async
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│  NGINX (:80) — /api/* → backend · /* → frontend                    │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│  FRONTEND React 18 (:3000) — frontend/                              │
│  Courbe J+1→J+5 · SHAP cascade · Donut piliers                     │
│  Articles sources (ChromaDB → news_corpus) · Backtest              │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 3. Structure complète du projet

```text
SentixPredict/
│
├── README.md · ARCHITECTURE.md · SPRINT.md · GEMINI.md
│
├── docs/
│   ├── DECISIONS.md
│   ├── PRODUCT_VISION.md
│   └── agent_contexts/
│       ├── AGENT_CONTEXT_ETL.md
│       ├── AGENT_CONTEXT_NLP.md
│       ├── AGENT_CONTEXT_FEATURES.md
│       ├── AGENT_CONTEXT_ML.md
│       ├── AGENT_CONTEXT_BACKTEST.md
│       ├── AGENT_CONTEXT_SHAP.md
│       ├── AGENT_CONTEXT_API.md
│       ├── AGENT_CONTEXT_FRONTEND.md
│       └── AGENT_CONTEXT_DEVOPS.md
│
├── backend/
│   └── app/
│       ├── main.py
│       ├── routers/
│       │   ├── predictions.py
│       │   ├── history.py
│       │   ├── backtest.py
│       │   ├── health.py
│       │   └── news.py
│       ├── schemas/
│       │   ├── prediction.py
│       │   ├── backtest.py
│       │   └── news.py
│       ├── services/
│       │   ├── prediction_service.py
│       │   ├── cache_service.py
│       │   └── news_service.py
│       └── middleware/cors.py
│   └── Dockerfile
│
├── frontend/
│   └── src/
│       ├── pages/Dashboard.tsx · History.tsx · Backtest.tsx · News.tsx
│       ├── components/
│       │   ├── SignalCard.tsx · ProbabilityBar.tsx · ShapWaterfall.tsx
│       │   ├── PillarChart.tsx · PerformanceChart.tsx · BacktestTable.tsx
│       │   ├── TickerSelector.tsx · NewsSearch.tsx
│       ├── hooks/useSignal.ts · useHistory.ts · useBacktest.ts · useNews.ts
│       ├── api/client.ts
│       └── types/index.ts
│   ├── package.json · vite.config.ts · tsconfig.json · Dockerfile
│
├── src/
│   ├── config/config.py
│   ├── data/
│   │   ├── market_data.py
│   │   ├── fred_data.py
│   │   ├── gdelt_fetcher.py
│   │   ├── rss_fetcher.py
│   │   ├── reddit_client.py
│   │   ├── options_data.py
│   │   ├── institutional_data.py
│   │   └── etl.py
│   ├── nlp/
│   │   ├── sentiment.py
│   │   ├── embeddings.py
│   │   └── aggregation.py
│   ├── features/
│   │   ├── technical.py
│   │   ├── fundamental.py
│   │   ├── institutional.py
│   │   ├── sentiment.py
│   │   └── fusion.py
│   ├── models/
│   │   ├── train.py
│   │   ├── predict.py
│   │   ├── evaluate.py
│   │   ├── backtest.py
│   │   └── explainer.py
│   └── utils/logger.py · helpers.py
│
├── nginx/nginx.conf
│
├── scripts/
│   ├── bootstrap_market_data.py
│   ├── bootstrap_gdelt.py
│   ├── bootstrap_fred.py
│   └── init_chroma.py
│
├── dags/sentixpredict_daily.py
├── notebooks/ (01→06)
├── tests/
│   ├── test_data.py · test_nlp.py · test_features.py
│   ├── test_models.py · test_api.py · test_frontend.py
│   └── test_integration.py
│
├── data/
│   ├── raw/market/ · raw/macro/ · raw/news/
│   ├── processed/embeddings/ · processed/features/
│   └── final/
│
├── models/
├── reports/plots/
│
├── dvc.yaml
├── dvc.lock
├── .dvc/config
├── docker-compose.yml
├── requirements.txt
├── Makefile
├── .env.example
└── .gitignore
```

---

## 4. Schéma PostgreSQL — tables complètes

### Extensions requises
```sql
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;
CREATE EXTENSION IF NOT EXISTS "pgcrypto";   -- pour gen_random_uuid()
```

### Table : `market_data`
```sql
CREATE TABLE market_data (
    id         SERIAL      PRIMARY KEY,
    ticker     VARCHAR(10) NOT NULL,
    date       DATE        NOT NULL,
    open       FLOAT       NOT NULL,
    high       FLOAT       NOT NULL,
    low        FLOAT       NOT NULL,
    close      FLOAT       NOT NULL,
    volume     BIGINT      NOT NULL,
    created_at TIMESTAMP   DEFAULT NOW(),
    UNIQUE (ticker, date)
);
CREATE INDEX idx_market_data_ticker_date ON market_data(ticker, date DESC);
```

### Table : `news_corpus` — texte conservé pour explicabilité et DVC
```sql
CREATE TABLE news_corpus (
    article_uuid    UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    source          VARCHAR(100) NOT NULL,
    title           TEXT         NOT NULL,
    summary         TEXT,                     -- conservé toujours
    full_text       TEXT,                     -- conservé si disponible
    url             TEXT,
    published_at    TIMESTAMP    NOT NULL,    -- UTC strict
    ticker_mentions VARCHAR(10)[],            -- tickers mentionnés
    sentiment_score FLOAT        NOT NULL,    -- score FinBERT [-1, +1]
    embedding_model VARCHAR(100) NOT NULL,    -- ex: 'ProsusAI/finbert@4.38.0'
    created_at      TIMESTAMP    DEFAULT NOW()
);
CREATE INDEX idx_news_corpus_published_at ON news_corpus(published_at DESC);
CREATE INDEX idx_news_corpus_sentiment    ON news_corpus(sentiment_score);
CREATE INDEX idx_news_corpus_source       ON news_corpus(source);
```

### Table : `sentiment_daily`
```sql
CREATE TABLE sentiment_daily (
    id                      SERIAL      PRIMARY KEY,
    ticker                  VARCHAR(10) NOT NULL,
    date                    DATE        NOT NULL,
    -- Presse financière (FinBERT)
    news_sentiment_mean     FLOAT       NOT NULL,
    news_sentiment_max_pos  FLOAT       NOT NULL,
    news_sentiment_max_neg  FLOAT       NOT NULL,
    news_sentiment_std      FLOAT       NOT NULL,
    news_sentiment_lag1     FLOAT,
    news_article_count      INTEGER     NOT NULL,
    -- Reddit WSB
    reddit_post_mean        FLOAT,
    reddit_comm_mean        FLOAT,
    reddit_positivity_ratio FLOAT,
    reddit_mention_count    INTEGER,
    -- Indices d'attention
    fear_greed_index        FLOAT,
    aaii_bullish            FLOAT,
    aaii_bearish            FLOAT,
    google_trends           FLOAT,
    created_at              TIMESTAMP   DEFAULT NOW(),
    UNIQUE (ticker, date)
);
```

### Table : `macro_fundamental_data`
```sql
CREATE TABLE macro_fundamental_data (
    id                SERIAL      PRIMARY KEY,
    ticker            VARCHAR(10) NOT NULL,   -- 'GLOBAL' pour indices macro
    date              DATE        NOT NULL,
    -- Macro FRED
    fedfunds          FLOAT,
    cpi_yoy           FLOAT,
    unrate            FLOAT,
    t2y               FLOAT,
    t10y              FLOAT,
    spread_10y_2y     FLOAT,
    hy_credit_spread  FLOAT,
    -- Fondamentaux entreprise
    pe_ratio          FLOAT,
    pe_ratio_vs_hist  FLOAT,
    eps_growth        FLOAT,
    earnings_surprise FLOAT,
    analyst_revision  FLOAT,
    debt_equity       FLOAT,
    published_at      TIMESTAMP   NOT NULL,   -- date publication réelle FRED
    UNIQUE (ticker, date)
);
```

### Table : `institutional_structure_data`
```sql
CREATE TABLE institutional_structure_data (
    id                 SERIAL      PRIMARY KEY,
    ticker             VARCHAR(10) NOT NULL,
    date               DATE        NOT NULL,
    put_call_ratio     FLOAT,
    call_volume        FLOAT,
    put_volume         FLOAT,
    open_interest      FLOAT,
    implied_volatility FLOAT,
    vix                FLOAT,
    iv_skew            FLOAT,
    gex_proxy          FLOAT,
    dix                FLOAT,
    short_interest     FLOAT,
    sec_13f_score      FLOAT,
    UNIQUE (ticker, date)
);
```

### Table : `features_daily` — ~120 colonnes — Hypertable TimescaleDB
```sql
CREATE TABLE features_daily (
    date    DATE        NOT NULL,
    ticker  VARCHAR(10) NOT NULL,

    -- ── PILIER 1 : Marché & Techniques (35 variables) ─────────────────
    -- Prix de base
    open          FLOAT, high         FLOAT, low          FLOAT,
    close         FLOAT, volume       BIGINT,
    -- Tendances & Moyennes mobiles
    ema_9         FLOAT, ema_21       FLOAT, ema_50       FLOAT,
    ema_200       FLOAT, price_vs_ema50 FLOAT,
    supertrend    FLOAT,
    -- Momentum
    rsi_14        FLOAT,
    macd          FLOAT, macd_signal  FLOAT, macd_hist    FLOAT,
    stoch_k       FLOAT, stoch_d      FLOAT,
    roc_10        FLOAT,
    -- Volatilité
    atr_14        FLOAT,
    bb_pct_b      FLOAT, bb_width     FLOAT,
    volatility_5d FLOAT, volatility_20d FLOAT,
    -- Flux de capitaux
    obv           FLOAT, cmf          FLOAT, vwap_20      FLOAT,
    volume_ratio  FLOAT,
    -- Momentum prix
    momentum_5    FLOAT, momentum_10  FLOAT, momentum_20  FLOAT,

    -- ── PILIER 2 : Fondamentaux & Macro FRED (30 variables) ───────────
    fedfunds          FLOAT, cpi_yoy          FLOAT, unrate          FLOAT,
    t2y               FLOAT, t10y             FLOAT,
    spread_10y_2y     FLOAT, hy_credit_spread FLOAT,
    pe_ratio          FLOAT, pe_ratio_vs_hist FLOAT,
    eps_growth        FLOAT, earnings_surprise FLOAT,
    analyst_revision  FLOAT, debt_equity      FLOAT,
    -- Calendrier macro (fenêtres d'événements)
    days_to_fomc      INTEGER, pre_fomc_48h   BOOLEAN,
    days_to_cpi       INTEGER, pre_cpi_48h    BOOLEAN,
    days_to_nfp       INTEGER,
    earnings_window   BOOLEAN,
    opex_week         BOOLEAN,
    -- Régime de marché
    market_regime     VARCHAR(20),             -- 'bull'|'bear'|'high_vol'|'recovery'
    vix_percentile    FLOAT,

    -- ── PILIER 3 : Institutionnel & Structure (30 variables) ───────────
    put_call_ratio    FLOAT, call_volume       FLOAT, put_volume      FLOAT,
    open_interest     FLOAT, implied_volatility FLOAT, vix            FLOAT,
    iv_skew           FLOAT, gex_proxy         FLOAT, dix             FLOAT,
    short_interest    FLOAT, sec_13f_score     FLOAT,
    -- Inter-marchés
    soxx_ret5d        FLOAT,   -- Semi-conducteurs (corrélation Nasdaq)
    hyg_ret5d         FLOAT,   -- High Yield ETF (appétit risque)
    dxy_ret5d         FLOAT,   -- Dollar Index
    nikkei_ret1d      FLOAT,   -- Nikkei overnight (direction avant ouverture)
    gold_ret5d        FLOAT,   -- Or (valeur refuge)
    sp500_corr20d     FLOAT,   -- Corrélation 20j vs S&P500

    -- ── PILIER 4 : Sentiment NLP & Attention (25 variables) ───────────
    -- Presse financière (FinBERT)
    news_sentiment_mean    FLOAT, news_sentiment_max_pos FLOAT,
    news_sentiment_max_neg FLOAT, news_sentiment_std     FLOAT,
    news_sentiment_lag1    FLOAT, news_article_count     INTEGER,
    fear_index             FLOAT,   -- proportion articles < -0.3
    -- Reddit WallStreetBets
    reddit_post_mean       FLOAT, reddit_comm_mean        FLOAT,
    reddit_positivity_ratio FLOAT, reddit_mention_count  INTEGER,
    -- Indices d'attention
    fear_greed_index       FLOAT,
    aaii_bullish           FLOAT, aaii_bearish           FLOAT,
    google_trends          FLOAT,

    -- ── LABELS CIBLES (5 horizons indépendants) ───────────────────────
    returns_j1  FLOAT, label_j1 VARCHAR(20),
    returns_j2  FLOAT, label_j2 VARCHAR(20),
    returns_j3  FLOAT, label_j3 VARCHAR(20),
    returns_j4  FLOAT, label_j4 VARCHAR(20),
    returns_j5  FLOAT, label_j5 VARCHAR(20),

    PRIMARY KEY (date, ticker)
);

-- Hypertable TimescaleDB
SELECT create_hypertable('features_daily', 'date', if_not_exists => TRUE);

-- Index essentiels
CREATE INDEX idx_features_ticker_date ON features_daily(ticker, date DESC);
CREATE INDEX idx_features_label_j3    ON features_daily(label_j3)
    WHERE label_j3 IS NOT NULL;
```

### Table : `predictions`
```sql
CREATE TABLE predictions (
    id              SERIAL      PRIMARY KEY,
    ticker          VARCHAR(10) NOT NULL,
    date            DATE        NOT NULL,
    horizon         INTEGER     NOT NULL,   -- 1, 2, 3, 4, 5
    signal          VARCHAR(20) NOT NULL,   -- 'Bullish'|'Neutral'|'Correction'|'Crush'
    prob_bullish    FLOAT       NOT NULL,
    prob_neutral    FLOAT       NOT NULL,
    prob_correction FLOAT       NOT NULL,
    prob_crush      FLOAT       NOT NULL,
    confidence      FLOAT       NOT NULL,
    model_version   VARCHAR(50) NOT NULL,   -- ex: 'xgb_QQQ_J3_fold5_v1'
    shap_json       JSONB,
    created_at      TIMESTAMP   DEFAULT NOW(),
    UNIQUE (ticker, date, horizon, model_version)
);
CREATE INDEX idx_predictions_ticker_date ON predictions(ticker, date DESC);
```

### Collection ChromaDB
```
Nom        : sentix_news_vectors
Embedding  : FinBERT natif (Dense vectors 768d)
Distance   : cosine
Metadata   : {
    'article_uuid'    : str,   ← clé de jointure → news_corpus PostgreSQL
    'date'            : str,   ← YYYY-MM-DD
    'source'          : str,
    'sentiment_score' : float,
    'ticker_mentions' : list[str]
}
```

---

## 5. DVC — Pipeline reproductible

```yaml
# dvc.yaml
stages:

  bootstrap_market:
    cmd: python scripts/bootstrap_market_data.py
    deps:
      - scripts/bootstrap_market_data.py
      - src/config/config.py
    outs:
      - data/raw/market/

  bootstrap_fred:
    cmd: python scripts/bootstrap_fred.py
    deps:
      - scripts/bootstrap_fred.py
    outs:
      - data/raw/macro/

  bootstrap_news:
    cmd: python scripts/bootstrap_gdelt.py
    deps:
      - scripts/bootstrap_gdelt.py
    outs:
      - data/raw/news/           # textes bruts conservés — jamais purgés

  run_finbert:
    cmd: python -m src.nlp.sentiment --mode batch
    deps:
      - data/raw/news/
      - src/nlp/sentiment.py
      - src/nlp/embeddings.py
    outs:
      - data/processed/embeddings/
    metrics:
      - reports/nlp_metrics.json:
          cache: false
    # nlp_metrics.json contient :
    # { "model": "ProsusAI/finbert", "version": "4.38.0",
    #   "articles_processed": int, "mean_score": float }

  build_features:
    cmd: python -m src.features.fusion --mode batch
    deps:
      - data/raw/market/
      - data/raw/macro/
      - data/processed/embeddings/
      - src/features/
    outs:
      - data/processed/features/

  train:
    cmd: python -m src.models.train
    deps:
      - data/processed/features/
      - src/models/train.py
      - src/config/config.py
    outs:
      - models/
    metrics:
      - reports/metrics.json:
          cache: false
    plots:
      - reports/plots/:
          cache: false
```

---

## 6. Interfaces publiques entre modules

### 6.1 ETL → NLP

```python
# src/data/rss_fetcher.py
def get_news_for_date(date: datetime.date) -> pd.DataFrame:
    """
    Colonnes : article_uuid(str), title(str), summary(str),
               full_text(str|None), source(str), url(str),
               published_at(datetime UTC)
    Règle : published_at < 20:00 UTC pour appartenir au jour J
    """
```

### 6.2 NLP → PostgreSQL + ChromaDB

```python
# src/nlp/sentiment.py
def process_text_pipeline(
    articles: pd.DataFrame
) -> tuple[list[dict], list[dict]]:
    """
    Le texte brut (title, summary, full_text) est CONSERVÉ dans news_corpus.
    Il n'est jamais purgé — nécessaire pour explicabilité et reproductibilité DVC.

    Returns :
        news_corpus_rows    → PostgreSQL news_corpus
                              {article_uuid, title, summary, full_text, url,
                               source, published_at, sentiment_score, embedding_model}
        chromadb_embeddings → ChromaDB sentix_news_vectors
                              {article_uuid, embedding[768], metadata}
    """
```

### 6.3 NLP → Features

```python
# src/nlp/aggregation.py
def get_sentiment_features(
    ticker: str,
    date: datetime.date
) -> dict:
    """
    Returns :
    {
        'news_sentiment_mean':    float,
        'news_sentiment_max_pos': float,
        'news_sentiment_max_neg': float,
        'news_sentiment_std':     float,
        'news_sentiment_lag1':    float | None,
        'news_article_count':     int,
        'fear_index':             float,
        'reddit_post_mean':       float | None,
        'reddit_comm_mean':       float | None,
        'reddit_positivity_ratio': float | None,
        'reddit_mention_count':   int | None,
        'fear_greed_index':       float | None,
        'aaii_bullish':           float | None,
        'aaii_bearish':           float | None,
        'google_trends':          float | None,
    }
    """
```

### 6.4 Features → Modèles

```python
# src/features/fusion.py
def get_feature_matrix(
    ticker: str,
    start: datetime.date,
    end: datetime.date,
    horizon: int   # 1, 2, 3, 4, 5
) -> pd.DataFrame:
    """
    ~120 colonnes, aucun NaN, forward fill appliqué sur macro.
    Label cible = label_j{horizon} / returns_j{horizon}.
    StandardScaler NON appliqué — responsabilité de train.py.
    Derniers {horizon} jours sans label → exclus.
    """
```

### 6.5 Modèles → Backend

```python
# src/models/predict.py
def predict_curve(ticker: str, date: datetime.date) -> dict:
    """
    Appelle les 5 modèles indépendants. Retourne la courbe complète.

    Returns :
    {
        'ticker': str,
        'date':   str,
        'curve': [
            {
                'horizon':      int,            # 1, 2, 3, 4, 5
                'signal':       str,
                'confidence':   float,
                'probabilities': {
                    'bullish': float, 'neutral': float,
                    'correction': float, 'crush': float
                },
                'shap': {
                    'top_features': [
                        {'feature': str, 'value': float,
                         'shap_value': float, 'pillar': str}
                        ...  # top 5
                    ],
                    'pillar_contribution': {
                        'market': float, 'fundamental': float,
                        'institutional': float, 'sentiment': float
                        # somme = 1.0
                    }
                }
            },
            ...  # 5 horizons
        ],
        'model_versions': {'j1': str, 'j2': str, 'j3': str, 'j4': str, 'j5': str}
    }
    """
```

### 6.6 Backend → Frontend (contrats API REST)

```
GET  /api/health
GET  /api/signal?ticker=QQQ&date=2026-06-14       ← courbe J+1→J+5 complète
GET  /api/explain?ticker=QQQ&date=2026-06-14&horizon=3  ← SHAP + articles sources
GET  /api/history?ticker=QQQ&days=30
GET  /api/backtest/summary?ticker=QQQ
GET  /api/news/search?query=fed+rate&n=5          ← recherche sémantique ChromaDB
GET  /api/news/latest?ticker=QQQ&days=7
```

#### Réponse `/api/explain` — articles sources depuis news_corpus

```json
{
  "ticker": "QQQ",
  "date": "2026-06-14",
  "horizon": 3,
  "shap": {
    "top_features": [
      {"feature": "pe_ratio_vs_hist", "value": 1.21,
       "shap_value": 0.21, "pillar": "fundamental"},
      {"feature": "put_call_ratio", "value": 1.42,
       "shap_value": 0.18, "pillar": "institutional"},
      {"feature": "news_sentiment_mean", "value": -0.38,
       "shap_value": 0.15, "pillar": "sentiment"}
    ],
    "pillar_contribution": {
      "market": 0.22, "fundamental": 0.38,
      "institutional": 0.25, "sentiment": 0.15
    }
  },
  "supporting_articles": [
    {
      "article_uuid": "uuid-1234",
      "title": "NVIDIA faces supply chain constraints on Blackwell",
      "summary": "NVIDIA warned investors that supply chain disruption...",
      "url": "https://reuters.com/...",
      "source": "Reuters",
      "sentiment_score": -0.82,
      "published_at": "2026-06-14T07:14:00Z"
    }
  ]
}
```

### 6.7 Types TypeScript — frontend/src/types/index.ts

```typescript
export type TickerType  = 'QQQ' | 'SPY' | 'AAPL' | 'NVDA' | 'MSFT'
export type SignalType  = 'Bullish' | 'Neutral' | 'Correction' | 'Crush'
export type PillarType  = 'market' | 'fundamental' | 'institutional' | 'sentiment'
export type HorizonType = 1 | 2 | 3 | 4 | 5

export interface ShapFeature {
  feature:    string
  value:      number
  shap_value: number
  pillar:     PillarType
}

export interface PillarContribution {
  market:        number
  fundamental:   number
  institutional: number
  sentiment:     number
}

export interface HorizonPrediction {
  horizon:       HorizonType
  signal:        SignalType
  confidence:    number
  probabilities: { bullish: number; neutral: number; correction: number; crush: number }
  shap: {
    top_features:        ShapFeature[]
    pillar_contribution: PillarContribution
  }
}

export interface PredictionCurve {
  ticker:         TickerType
  date:           string
  curve:          HorizonPrediction[]
  model_versions: Record<string, string>
}

export interface SupportingArticle {
  article_uuid:    string
  title:           string
  summary:         string
  url:             string
  source:          string
  sentiment_score: number
  published_at:    string
}

export interface ExplainResponse {
  ticker:              TickerType
  date:                string
  horizon:             HorizonType
  shap: {
    top_features:        ShapFeature[]
    pillar_contribution: PillarContribution
  }
  supporting_articles: SupportingArticle[]
}

export interface StrategyResult {
  name:         string
  total_return: number
  sharpe_ratio: number
  max_drawdown: number
  win_rate:     number | null
  n_trades:     number
}

export interface BacktestSummary {
  ticker:     TickerType
  period:     { start: string; end: string }
  strategies: StrategyResult[]
  ablation:   { f1_with_nlp: number; f1_without_nlp: number; lift: number }
}
```

---

## 7. Services Docker — 7 services

| Service | Image | Port | Rôle |
|---|---|---|---|
| `postgres` | timescale/timescaledb:latest-pg16 | 5432 | Base principale + TimescaleDB |
| `chromadb` | chromadb/chroma:latest | 8002 | Embeddings 768d + recherche sémantique |
| `mlflow` | ghcr.io/mlflow/mlflow | 5000 | Tracking 125 runs + registre modèles |
| `airflow` | apache/airflow:2.8.1 | 8080 | DAG quotidien 21h UTC |
| `backend` | ./backend | 8000 | FastAPI REST API |
| `frontend` | ./frontend | 3000 | React 18 dashboard |
| `nginx` | nginx:alpine | 80 | Reverse proxy |

---

## 8. Règles non négociables

### Données
- `RANDOM_SEED = 42` — NumPy, Scikit-Learn, XGBoost, PyTorch, partout
- `TICKERS = ['QQQ', 'SPY', 'AAPL', 'NVDA', 'MSFT']` — jamais hardcodé
- `HORIZONS = [1, 2, 3, 4, 5]` — 5 modèles indépendants, jamais séquentiels
- Timestamps UTC partout en base de données
- `published_at < 20:00 UTC` pour appartenir au jour J
- FRED : `published_at` réelle (vintage), jamais la date de valeur
- **Texte brut conservé** dans `news_corpus` — title + summary + full_text

### Feature Engineering
- `StandardScaler` fitté **uniquement sur le train set**
- `min_periods` sur tous les indicateurs techniques
- Forward fill sur features macro mensuelles — dans `fusion.py` uniquement
- `news_sentiment_lag1` = valeur du jour J-1 depuis DB

### Modélisation
- Walk-forward uniquement — cross-validation classique **interdite**
- 5 modèles indépendants — **pas de prédiction séquentielle entre horizons**
- 125 runs MLflow (5 tickers × 5 horizons × 5 folds)
- Seuil décision Crush : **0.35** (pas 0.50)
- SHAP uniquement (TreeSHAP) — LIME **interdit**
- `pillar_contribution` normalisé : somme = 1.0

### NLP & Texte
- **Texte brut jamais purgé** — conservé pour explicabilité et reproductibilité DVC
- `embedding_model` stocké dans `news_corpus` pour traçabilité des versions FinBERT
- ChromaDB `article_uuid` = clé de jointure vers `news_corpus` PostgreSQL

### Backend
- Cache DB avant tout appel ML
- `/api/explain` : TreeSHAP + ChromaDB query + jointure `news_corpus`
- CORS pour `localhost:3000` et `frontend:3000`
- Tous les endpoints préfixés `/api/`

### Frontend
- Zéro accès DB direct — tout via HTTP
- TypeScript strict — zéro `any`
- Ticker et horizon synchronisés dans l'URL

### Code
- Python 3.11, type hints, docstrings obligatoires
- `src/utils/logger.py` — jamais `print()`
- Aucune clé API en dur — `.env` uniquement

---

## 9. Stack — versions exactes

### Backend / Pipeline ML
```
python                3.11
fastapi               >= 0.110
uvicorn               >= 0.27
pydantic              >= 2.5
xgboost               >= 2.0
tensorflow            >= 2.15
transformers          >= 4.38
torch                 >= 2.2
shap                  >= 0.44
chromadb              >= 0.5
sqlalchemy            >= 2.0
psycopg2              >= 2.9
yfinance              >= 0.2.36
fredapi               >= 0.5
praw                  >= 7.7
mlflow                >= 2.10
dvc                   >= 3.0
apache-airflow        >= 2.8
pandas                >= 2.1
numpy                 >= 1.26
scikit-learn          >= 1.4
imbalanced-learn      >= 0.12
ta                    >= 0.11
python-dotenv         >= 1.0
```

### Frontend
```
react                   18.x
typescript              5.x
vite                    5.x
tailwindcss             3.x
axios                   1.x
recharts                2.x
@tanstack/react-query   5.x
react-router-dom        6.x
```

---

## 10. Makefile racine

```makefile
.PHONY: up down build bootstrap init-chroma dvc-repro test logs clean status

up:
	docker compose up -d

build:
	docker compose up --build -d

down:
	docker compose down

init-chroma:
	docker compose exec backend python scripts/init_chroma.py

bootstrap:
	docker compose exec backend python scripts/bootstrap_market_data.py
	docker compose exec backend python scripts/bootstrap_fred.py
	docker compose exec backend python scripts/bootstrap_gdelt.py

dvc-repro:
	dvc repro

test:
	docker compose exec backend pytest tests/ -v --disable-warnings

logs:
	docker compose logs -f backend frontend

clean:
	docker compose down -v --remove-orphans
	docker system prune -f

status:
	docker compose ps
```

---

*ARCHITECTURE.md — SentixPredict MVP v3.1 — Juin 2026*
*Conservation texte brut · DVC pipeline complet · features_daily ~120 colonnes · news_corpus enrichie*
