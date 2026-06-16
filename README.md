# SentixPredict

## Prédiction directionnelle des marchés par fusion de données multimodales & NLP (2018-2026)

> Pipeline complet de bout en bout — collecte de données réelles, analyse de sentiment FinBERT,
> feature engineering ~120 variables, modélisation XGBoost+LSTM, explicabilité SHAP par pilier,
> API REST FastAPI, dashboard React et recherche sémantique ChromaDB.

```text
Sources réelles 2018-2026 → ETL Airflow → NLP FinBERT → 4 Piliers ~120 features
→ 5 modèles indépendants J+1→J+5 → SHAP + ChromaDB → FastAPI → React
```

[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.x-61DAFB.svg)](https://react.dev)
[![Docker](https://img.shields.io/badge/Docker-Compose-blue.svg)](https://docker.com)
[![MLflow](https://img.shields.io/badge/MLflow-2.10+-orange.svg)](https://mlflow.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Table des matières

1. [Vision et positionnement](#1-vision-et-positionnement)
2. [Stack technologique](#2-stack-technologique)
3. [Dataset réel 2018-2026](#3-dataset-réel-2018-2026)
4. [Architecture des données — 4 piliers](#4-architecture-des-données--4-piliers)
5. [Construction des labels](#5-construction-des-labels)
6. [Pipeline de données end-to-end](#6-pipeline-de-données-end-to-end)
7. [Modélisation et validation temporelle](#7-modélisation-et-validation-temporelle)
8. [Backtest sur données réelles](#8-backtest-sur-données-réelles)
9. [Interprétabilité SHAP & ChromaDB](#9-interprétabilité-shap--chromadb)
10. [Infrastructure et lancement](#10-infrastructure-et-lancement)
11. [Limites connues et roadmap](#11-limites-connues-et-roadmap)

---

## 1. Vision et positionnement

### Le problème adressé

Les marchés financiers sont influencés par deux types de signaux que la majorité des systèmes
traitent séparément :

- les **signaux quantitatifs** — prix, volumes, indicateurs techniques — qui capturent ce que
  le marché *fait*,
- les **signaux textuels** — actualités financières, sentiment Reddit, communications des banques
  centrales — qui capturent ce que le marché *anticipe*.

L'hypothèse centrale de SentixPredict est que la **fusion de ces quatre dimensions** (marché,
fondamentaux, institutionnel, NLP) produit un signal directionnel plus robuste que chacune prise
isolément. Cette hypothèse est testée et quantifiée sur des données historiques réelles
(2018-2026), jamais sur des simulations.

### Ce que SentixPredict produit concrètement

SentixPredict génère une **courbe prédictive J+1 → J+5** sur 5 tickers simultanément,
classifiée en quatre régimes de marché :

| Signal | Définition quantitative | Interprétation |
|---|---|---|
| **Bullish** | Rendement J+n > +1.5% | Hausse probable |
| **Neutral** | Rendement J+n entre −1.5% et +1.5% | Marché stable ou indécis |
| **Correction** | Rendement J+n entre −4% et −1.5% | Repli modéré probable |
| **Crush** | Rendement J+n < −4% | Forte correction probable |

**Tickers actifs :** `QQQ · SPY · AAPL · NVDA · MSFT`

**Horizons :** 5 modèles indépendants — un par horizon J+1, J+2, J+3, J+4, J+5.
Chaque signal est accompagné de son **explication SHAP par pilier** et des **articles de presse
sources** récupérés via ChromaDB.

### La plus-value démontrée

La valeur du projet est démontrée par :

1. Un **backtest honnête sur données out-of-sample** (2025-2026) comparant SentixPredict
   à trois baselines : Buy & Hold, Momentum 20j, Signal aléatoire calibré.
2. Une **ablation study NLP** — modèle avec vs sans features sentiment — qui mesure
   objectivement le lift apporté par FinBERT.
3. Une **explication SHAP par pilier** qui montre quelle dimension des données a le plus
   influencé chaque signal.

### Périmètre du MVP

**Inclus**

- 5 tickers simultanés : QQQ, SPY, AAPL, NVDA, MSFT
- Courbe prédictive J+1 → J+5 (5 modèles indépendants)
- ~120 features fusionnées, 4 piliers de données
- FinBERT local (ProsusAI/finbert) — score [-1,+1] + embeddings 768d
- ChromaDB — recherche sémantique + articles sources dans l'UI
- XGBoost + LSTM + Soft Voting par horizon
- SHAP par feature ET par pilier
- FastAPI + React 18 + TypeScript
- Docker Compose 7 services, reproductible en une commande
- DVC versioning datasets + MLflow tracking modèles

**Hors scope — Phase 2**

- Trading algorithmique ou exécution d'ordres
- Prédiction intraday ou haute fréquence
- Déploiement cloud, Kubernetes
- Agents IA autonomes

### Disclaimer

SentixPredict est un projet académique et de recherche. Le système ne constitue pas un conseil
financier, ne réalise aucun trading automatique et ne doit pas être utilisé pour prendre des
décisions d'investissement réelles. Les performances backtestées ne garantissent pas les
performances futures. Toutes les données utilisées sont publiques et librement accessibles.

---

## 2. Stack technologique

| Couche | Technologie | Version | Rôle |
|---|---|---|---|
| NLP sentiment | FinBERT (`ProsusAI/finbert`) | HuggingFace | Score [-1,+1] par article |
| NLP embeddings | FinBERT natif (768d) | HuggingFace | Vecteurs → ChromaDB |
| Base vectorielle | ChromaDB | ≥ 0.5 | Recherche sémantique + articles sources |
| ML principal | XGBoost | ≥ 2.0 | Classification directionnelle tabulaire |
| ML comparatif | LSTM (TensorFlow/Keras) | TF ≥ 2.15 | Dépendances temporelles 20j |
| Ensemble | Soft Voting | — | α × P_xgb + (1-α) × P_lstm |
| Explicabilité | SHAP (TreeSHAP) | ≥ 0.44 | Feature importance + pilier contribution |
| MLOps tracking | MLflow | ≥ 2.10 | 125 runs (5 tickers × 5 horizons × 5 folds) |
| MLOps versioning | DVC | ≥ 3.0 | Versioning datasets + modèles |
| API | FastAPI | ≥ 0.110 | 7 endpoints REST, Swagger auto-généré |
| Frontend | React 18 + TypeScript | 18.x / 5.x | Dashboard investisseur |
| Build frontend | Vite + TailwindCSS | 5.x / 3.x | SPA production |
| Base de données | PostgreSQL + TimescaleDB | PG 16 | Séries temporelles, hypertable |
| ORM | SQLAlchemy | ≥ 2.0 | Accès base de données |
| Orchestration | Apache Airflow | ≥ 2.8 | DAG quotidien 21h UTC |
| Reverse proxy | Nginx | alpine | Port :80 → backend/frontend |
| Conteneurisation | Docker Compose | ≥ 2.24 | 7 services, reproductible |
| Données marché | yfinance | ≥ 0.2.36 | OHLCV 5 tickers, period="max" |
| Données macro | fredapi | ≥ 0.5 | FRED vintages officiels |
| Données news | GDELT + BigQuery | — | Bootstrap historique 2018-2025 |
| Données news prod | RSS + NewsAPI | — | Flux quotidien |
| Données Reddit | PRAW | ≥ 7.7 | Reddit WSB sentiment |
| Indicateurs tech | ta | ≥ 0.11 | RSI, MACD, ATR, Bollinger... |
| Déséquilibre | imbalanced-learn | ≥ 0.12 | SMOTE classe Crush |

**Principe :** zéro dépendance cloud propriétaire dans le pipeline de prédiction.
Tous les modèles ML et NLP tournent localement.

---

## 3. Dataset réel 2018-2026

### Principe fondamental

> **Aucune donnée synthétique, aucune simulation, aucune interpolation non documentée.**
> Chaque ligne correspond à une observation réelle, datée précisément, telle qu'elle était
> disponible publiquement à ce moment. `RANDOM_SEED = 42` partout, sans exception.

### Couverture temporelle

| Période | Régime de marché | Événements clés |
|---|---|---|
| 2018 | Volatilité — guerre commerciale US/Chine | Correction −20% Q4 2018 |
| 2019 | Bull market stable | Détente Fed, reprise |
| 2020 | Crash COVID + rebond violent | −34% mars, +70% rebond |
| 2021 | Bull market retail / meme stocks | Sentiment NLP extrême |
| 2022 | Bear market Fed hawkish | −33% QQQ, hausse taux |
| 2023 | Rebond IA / Nvidia | +55% QQQ, momentum fort |
| 2024 | Élections US / consolidation AI | Régime mixte complexe |
| 2025 | Incertitude macro / géopolitique | Données récentes |
| 2026 (Q1-Q2) | Période test out-of-sample finale | Signal actuel |

### Sources de données

#### Prix de marché — yfinance (5 tickers)

```python
import yfinance as yf
TICKERS = ['QQQ', 'SPY', 'AAPL', 'NVDA', 'MSFT']
for ticker in TICKERS:
    df = yf.Ticker(ticker).history(period="max")  # Depuis 1999, sans limite
```

#### Indicateurs macroéconomiques — FRED API (vintages stricts)

| Indicateur | Code FRED | Description |
|---|---|---|
| Taux Fed Funds | `FEDFUNDS` | Taux directeur mensuel |
| Inflation CPI | `CPIAUCSL` | Indice des prix à la consommation |
| Taux chômage | `UNRATE` | Taux de chômage mensuel |
| Spread 10Y-2Y | `T10Y2Y` | Indicateur de récession |
| Rendement 2Y | `T2YY` | Taux court terme |
| HY Credit Spread | `BAMLH0A0HYM2` | Appétit pour le risque |

**Règle anti look-ahead bias FRED :** utilisation des vintages originaux via
`fred.get_series_vintage_dates()` — jamais les révisions rétrospectives.

#### News historiques — GDELT Project (bootstrap 2018-2025)

```sql
SELECT CAST(DATEADDED AS STRING) as date, SourceCommonName,
       DocumentIdentifier, Tone, V2Themes
FROM `gdelt-bq.gdeltv2.gkg`
WHERE DATE(PARSE_TIMESTAMP('%Y%m%d%H%M%S', CAST(DATEADDED AS STRING)))
      BETWEEN '2018-01-01' AND '2025-12-31'
  AND (V2Themes LIKE '%ECONOMY%' OR V2Themes LIKE '%FEDERAL_RESERVE%')
```

#### News production — RSS + NewsAPI (quotidien)

Sources : Reuters, Financial Times, Bloomberg, CNBC, Yahoo Finance.
**Règle timestamp :** `published_at < 20:00 UTC` pour appartenir au jour J.

#### Reddit WallStreetBets — PRAW

Subreddits : `r/wallstreetbets`, `r/stocks`, `r/investing`.
Variables : `reddit_post_mean`, `reddit_comm_mean`, `reddit_positivity_ratio`,
`reddit_mention_count`.

---

## 4. Architecture des données — 4 piliers

Le pipeline fusionne ~120 features horodatées en UTC strict. Les fréquences mixtes
(macro mensuelle vs prix quotidien) sont gérées par forward fill dans `fusion.py`.

| Pilier | Source | Variables | Fréquence |
|---|---|---|---|
| **1 — Marché & Techniques** | yfinance | 35 | Journalier |
| **2 — Fondamentaux & Macro** | FRED · EDGAR | 30 | Mensuel (ffill) |
| **3 — Institutionnel** | yfinance · Tradier · SEC | 30 | Journalier |
| **4 — Sentiment NLP** | RSS · Reddit · AAII | 25 | Quotidien |

### Pilier 1 — Marché & Techniques (35 variables)

EMA 9/21/50/200 · Price vs EMA50 · SuperTrend · RSI 14 · MACD/Signal/Hist ·
Stochastique %K/%D · ROC 10j · ATR 14 · Bollinger %B/Width · Volatilité 5j/20j ·
OBV · CMF · VWAP 20j · Volume ratio · Momentum 5/10/20j

### Pilier 2 — Fondamentaux & Macro (30 variables)

Fed Funds Rate · CPI YoY · Chômage · Rendements 2Y/10Y · Spread 10Y-2Y ·
HY Credit Spread · P/E vs historique · EPS Growth · Surprise résultats ·
Révisions analystes · Ratio Dette/Capitaux

### Pilier 3 — Institutionnel & Structure (30 variables)

Put/Call Ratio · Call/Put Volume · Open Interest · Implied Volatility · VIX ·
IV Skew · GEX Proxy · Dark Pool Index · Short Interest · SEC 13F score

### Pilier 4 — Sentiment NLP & Attention (25 variables)

FinBERT mean/max_pos/max_neg/std/lag1 · Fear index · Article count ·
Reddit post mean · Reddit comment mean · Reddit positivity ratio ·
Reddit mention volume · Fear & Greed Index · AAII Bullish/Bearish ·
Google Trends

### Flux NLP — double output FinBERT

```
Article brut (title + summary)
    │
    ▼ FinBERT (ProsusAI/finbert) — inférence locale
    ├── Score [-1, +1] ──────────────────→ PostgreSQL (news_corpus + sentiment_daily)
    └── Embedding 768d ──────────────────→ ChromaDB (sentix_news_vectors)
        metadata: {article_uuid, date, source, sentiment_score, ticker_mentions}

# Le texte brut est purgé après inférence — seuls les représentations numériques sont conservées
```

`article_uuid` est la clé de jointure entre ChromaDB et la table `news_corpus` PostgreSQL.

---

## 5. Construction des labels

Les labels sont construits exclusivement à partir des prix de clôture réels, sans annotation
manuelle ni données synthétiques. **5 labels par ligne** — un par horizon.

```python
# Pour chaque horizon h ∈ [1, 2, 3, 4, 5]
returns_jh = (close[J+h] - close[J]) / close[J]

# Seuils (calibrés sur la distribution historique réelle QQQ 2018-2026)
Bullish    : returns_jh > +0.015
Neutral    : -0.015 <= returns_jh <= +0.015
Correction : -0.04 < returns_jh < -0.015
Crush      : returns_jh <= -0.04
```

**Seuil de décision Crush abaissé à 0.35** (vs 0.50 standard) — le coût d'un Crush
manqué est économiquement plus élevé qu'une fausse alerte Correction.

---

## 6. Pipeline de données end-to-end

```text
┌─────────────────────────────────────────────────────────────────────┐
│  SOURCES RÉELLES                                                    │
│  yfinance · FRED · GDELT · RSS · Reddit · Options · SEC EDGAR       │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼ (Airflow DAG — 21h00 UTC, lun-ven)
┌─────────────────────────────────────────────────────────────────────┐
│  ETL — src/data/                                                    │
│  Collecte · Déduplication · Timestamp UTC · Validation · PostgreSQL │
└──────────────┬──────────────────────────────────────────────────────┘
               │
       ┌───────┴────────┐
       ▼                ▼
┌──────────────┐  ┌─────────────────────────────────────────────────┐
│  NLP FinBERT │  │  Features Techniques + Macro + Institutionnel    │
│  src/nlp/    │  │  src/features/technical.py + fundamental.py      │
│              │  │  + institutional.py                              │
│  → PostgreSQL│  └──────────────────────────┬──────────────────────┘
│  → ChromaDB  │                             │
└──────┬───────┘                             │
       └────────────────┬────────────────────┘
                        ▼
┌─────────────────────────────────────────────────────────────────────┐
│  FUSION — src/features/fusion.py                                    │
│  ~120 features · ffill macro · Zéro NaN · Labels J+1→J+5           │
│  → features_daily (Hypertable TimescaleDB)                         │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│  5 MODÈLES INDÉPENDANTS — src/models/train.py                       │
│  XGBoost_J1 + LSTM_J1 → Soft Voting → P_J1                         │
│  XGBoost_J2 + LSTM_J2 → Soft Voting → P_J2                         │
│  XGBoost_J3 + LSTM_J3 → Soft Voting → P_J3                         │
│  XGBoost_J4 + LSTM_J4 → Soft Voting → P_J4                         │
│  XGBoost_J5 + LSTM_J5 → Soft Voting → P_J5                         │
│  Walk-forward 5 folds · 125 runs MLflow · SHAP par pilier           │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│  BACKEND FastAPI (:8000) — backend/                                 │
│  /api/signal · /api/explain · /api/history                          │
│  /api/backtest · /api/news/search · /api/news/latest                │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ JSON
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│  FRONTEND React 18 (:3000) — frontend/                              │
│  Courbe J+1→J+5 · SHAP cascade · Donut piliers                     │
│  Articles sources ChromaDB · Backtest vs baselines                  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 7. Modélisation et validation temporelle

### 5 modèles indépendants — un par horizon

```
Modèle J+1 : XGBoost + LSTM entraîné sur label_j1
Modèle J+2 : XGBoost + LSTM entraîné sur label_j2
Modèle J+3 : XGBoost + LSTM entraîné sur label_j3
Modèle J+4 : XGBoost + LSTM entraîné sur label_j4
Modèle J+5 : XGBoost + LSTM entraîné sur label_j5
```

**Soft Voting standard** (pas séquentiel) :
```
P_final(h) = α × P_xgboost(h) + (1-α) × P_lstm(h)
α ∈ [0.55, 0.70] — optimisé sur la validation de chaque fold
```

### Walk-forward officiel (indépendant par ticker ET par horizon)

```
Fold 1 : Train 2018-2021  →  Test 2022
Fold 2 : Train 2018-2022  →  Test 2023
Fold 3 : Train 2018-2023  →  Test 2024
Fold 4 : Train 2018-2024  →  Test 2025
Fold 5 : Train 2018-2025  →  Test 2026 Q1-Q2  ← out-of-sample final
```

Total : **125 runs MLflow** (5 tickers × 5 horizons × 5 folds).
Cross-validation classique **interdite** — data leakage temporel.

### XGBoost — configuration

```python
XGB_PARAMS = {
    'n_estimators': 500, 'max_depth': 4, 'learning_rate': 0.05,
    'subsample': 0.8, 'colsample_bytree': 0.8,
    'objective': 'multi:softprob', 'num_class': 4,
    'random_state': 42,
}
# scale_pos_weight calculé par fold pour la classe Crush
# Alternative SMOTE si déséquilibre > 10:1
```

### LSTM — architecture

```
Input : (batch, 20, n_features_pilier1)   # fenêtre 20 jours ouvrés
→ LSTM(128) → Dropout(0.3)
→ LSTM(64)  → Dropout(0.3)
→ Dense(32, relu)
→ Dense(4, softmax)                        # 4 classes
Adam(lr=0.001) · epochs=50 · early_stopping(patience=10)
```

### Métriques cibles (Fold 5 out-of-sample)

| Métrique | Seuil minimum | Cible |
|---|---|---|
| F1 Macro (Crush + Bullish) | 0.52 | 0.60 |
| AUC-ROC Multiclasse (OvR) | 0.62 | 0.70 |
| Précision sur Crush | 0.55 | 0.65 |
| Rappel sur Crush | 0.45 | 0.55 |

---

## 8. Backtest sur données réelles

**Période :** 2025-2026 Q1-Q2 (Fold 5 out-of-sample uniquement).
**Paramètres :** capital 100 000$ · frais 0.10% · slippage 0.05% · Long only.

| Stratégie | Description |
|---|---|
| **SentixPredict** | Long si signal Bullish, cash sinon |
| **Buy & Hold** | 100% investi en permanence |
| **Momentum 20j** | Long si close > MA20, cash sinon |
| **Signal aléatoire** | Calibré sur distribution réelle des classes (seed=42) |

**Métriques :** Rendement cumulé · Sharpe Ratio · Max Drawdown · Win Rate · Calmar Ratio

### Ablation study NLP

```python
# Modèle A : toutes les features (~120)
# Modèle B : sans colonnes sentiment_*, reddit_*, fear_*, aaii_*, google_trends
# → Lift = F1_macro(A) - F1_macro(B)
```

Le lift NLP est la démonstration centrale de la valeur ajoutée du module FinBERT.

---

## 9. Interprétabilité SHAP & ChromaDB

### SHAP par feature ET par pilier

Chaque prédiction expose :
- Top 5 features avec `feature`, `value`, `shap_value`, `pillar`
- `pillar_contribution` normalisé (somme = 1.0) :
  `market`, `fundamental`, `institutional`, `sentiment`

### Flux /api/explain — articles sources

```
1. GET /api/explain?ticker=QQQ&date=2026-06-11&horizon=3
2. TreeSHAP identifie pillar_contribution['sentiment'] dominant
3. ChromaDB query : vecteurs proches du sentiment négatif du jour J
4. Jointure article_uuid → news_corpus PostgreSQL
5. Réponse JSON : signal + SHAP + supporting_articles (titre · source · URL · score)
```

L'investisseur voit non seulement le signal mais les **articles exacts qui ont causé
la décision**.

---

## 10. Infrastructure et lancement

### Prérequis

- Docker Desktop ≥ 4.28
- Docker Compose ≥ 2.24
- 8 Go RAM minimum (FinBERT + PostgreSQL + Airflow)
- Clés API gratuites : FRED, NewsAPI, Reddit PRAW, Alpha Vantage

### Démarrage en une commande

```bash
git clone https://github.com/aochi22/SentixPredict.git
cd SentixPredict
cp .env.example .env          # Renseigner les clés API
make build                    # Docker Compose — 7 services
make init-chroma              # Initialiser la collection ChromaDB
make bootstrap                # Données historiques 2018-2026
make test                     # Vérification 100% tests verts
```

### Services

| Service | URL | Rôle |
|---|---|---|
| **Dashboard React** | http://localhost | UI investisseur (via Nginx :80) |
| **FastAPI** | http://localhost:8000 | API REST |
| **Swagger** | http://localhost:8000/api/docs | Documentation auto |
| **MLflow** | http://localhost:5000 | Tracking 125 runs |
| **Airflow** | http://localhost:8080 | DAG quotidien (admin/admin) |
| **ChromaDB** | http://localhost:8002 | Embeddings vectoriels |
| **PostgreSQL** | localhost:5432 | Base principale |

### Variables d'environnement (.env.example)

```dotenv
# Base de données
POSTGRES_USER=sentix
POSTGRES_PASSWORD=sentix_pwd_change_me
POSTGRES_DB=sentixpredict

# Airflow
AIRFLOW_FERNET_KEY=<générer: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())">

# MLOps
MLFLOW_TRACKING_URI=http://mlflow:5000

# ChromaDB
CHROMA_HOST=chromadb
CHROMA_PORT=8002

# APIs de données (toutes gratuites)
FRED_API_KEY=your_fred_key
NEWS_API_KEY=your_newsapi_key
ALPHA_VANTAGE_KEY=your_alpha_key
TRADIER_TOKEN=your_tradier_token
REDDIT_CLIENT_ID=your_reddit_id
REDDIT_CLIENT_SECRET=your_reddit_secret
REDDIT_USER_AGENT=SentixPredict/1.0
GOOGLE_APPLICATION_CREDENTIALS=/app/secrets/bigquery_key.json

# Reproductibilité
RANDOM_SEED=42
```

### Makefile — commandes principales

```bash
make build          # Docker Compose up --build
make init-chroma    # Initialiser collection ChromaDB sentix_news_vectors
make bootstrap      # Données 2018-2026 (market + FRED + GDELT)
make test           # pytest tests/ -v
make logs           # Logs backend + frontend
make dvc-repro      # Reproduire le pipeline DVC complet
make clean          # Reset complet (volumes inclus)
make status         # État des 7 services
```

### Structure du projet

```text
SentixPredict/
│
├── README.md · ARCHITECTURE.md · SPRINT.md · GEMINI.md
│
├── docs/
│   ├── DECISIONS.md               ← Journal des décisions
│   ├── PRODUCT_VISION.md          ← Document vision produit
│   └── agent_contexts/            ← 9 contextes agents IA
│
├── backend/                       ← FastAPI :8000
│   └── app/routers · schemas · services · middleware
│
├── frontend/                      ← React 18 + TypeScript :3000
│   └── src/pages · components · hooks · api · types
│
├── src/
│   ├── config/config.py           ← RANDOM_SEED=42, TICKERS, HORIZONS
│   ├── data/
│   │   ├── market_data.py         ← yfinance OHLCV 5 tickers
│   │   ├── fred_data.py           ← FRED vintages
│   │   ├── gdelt_fetcher.py       ← BigQuery bootstrap
│   │   ├── rss_fetcher.py         ← RSS production
│   │   ├── reddit_client.py       ← PRAW WSB
│   │   ├── options_data.py        ← Put/Call, IV, GEX, DIX
│   │   ├── institutional_data.py  ← Short Interest, SEC 13F
│   │   └── etl.py
│   ├── nlp/
│   │   ├── sentiment.py           ← FinBERT score → PostgreSQL
│   │   └── embeddings.py          ← FinBERT embedding 768d → ChromaDB
│   │   └── aggregation.py         ← Agrégation journalière
│   ├── features/
│   │   ├── technical.py           ← Pilier 1 (35 vars)
│   │   ├── fundamental.py         ← Pilier 2 (30 vars)
│   │   ├── institutional.py       ← Pilier 3 (30 vars)
│   │   ├── sentiment.py           ← Pilier 4 (25 vars)
│   │   └── fusion.py              ← Merge ~120 vars + labels J+1→J+5
│   ├── models/
│   │   ├── train.py               ← Walk-forward 5×5×5 runs MLflow
│   │   ├── predict.py             ← predict_curve() → courbe J+1→J+5
│   │   ├── evaluate.py            ← Métriques + ablation NLP
│   │   ├── backtest.py            ← Backtest financier Fold 5
│   │   └── explainer.py           ← TreeSHAP + pillar_contribution
│   └── utils/logger.py · helpers.py
│
├── nginx/nginx.conf               ← /api/* → :8000, /* → :3000
├── scripts/
│   ├── bootstrap_market_data.py
│   ├── bootstrap_fred.py
│   ├── bootstrap_gdelt.py
│   └── init_chroma.py             ← Collection sentix_news_vectors
├── dags/sentixpredict_daily.py    ← Airflow DAG 21h UTC lun-ven
├── notebooks/                     ← 01→06 exploration + démo
├── tests/                         ← test_data · nlp · features · models · api · integration
├── dvc.yaml                       ← Pipeline reproductible DVC
├── docker-compose.yml             ← 7 services
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## 11. Limites connues et roadmap

### Limites actuelles du MVP

| Limite | Impact | Mitigation |
|---|---|---|
| Données publiques gratuites | Qualité inférieure aux flux premium | Validé sur 8 ans de données réelles |
| FinBERT sur titre + résumé | Perd la nuance des articles complets | Pondération par source compensatoire |
| News en anglais uniquement | Biais géographique US | Sources sélectionnées représentatives |
| Pas de monitoring drift | Dégradation silencieuse possible | Détection manuelle via MLflow |
| Pas d'exécution d'ordres | Système informatif uniquement | Choix délibéré (réglementaire) |

### Roadmap Phase 2

**Court terme (3-6 mois)**
- Drift monitoring automatisé (PSI + précision rolling)
- Alertes email/Slack sur signal Crush détecté
- CI/CD GitHub Actions complet

**Moyen terme (6-12 mois)**
- Déploiement cloud AWS/GCP avec Kubernetes
- Extension 50+ tickers configurables
- Optimisation de portefeuille multi-actifs

**Long terme**
- API commerciale tierce
- Intégration flux options temps réel (Tradier Premium)
- Modèle de langage financier fine-tuné sur corpus propriétaire

---

*Dernière mise à jour : juin 2026 — SentixPredict MVP v3*
*5 tickers · Courbe J+1→J+5 · ChromaDB · ~120 features · 7 services Docker*
