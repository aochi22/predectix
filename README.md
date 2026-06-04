# 🔮 SentixPredict
## AI-Powered Market Sentiment & Direction Prediction

> Système d’analyse prédictive des marchés financiers basé sur la fusion de données quantitatives et textuelles.
>
> Prototype académique orienté production démontrant un pipeline complet NLP + Machine Learning appliqué à la finance.

---

# 📌 Vision du Projet

SentixPredict est un système d’analyse prédictive conçu pour anticiper les mouvements directionnels des marchés financiers sur des horizons courts (J+1 à J+7) à partir de :

- données de marché (OHLCV),
- indicateurs techniques,
- nouvelles financières,
- données macroéconomiques FRED,
- analyse de sentiment NLP.

Le projet démontre la construction complète d’un pipeline moderne d’intelligence artificielle appliqué aux marchés financiers :

```text
Collecte → NLP → Fusion Features → ML → Explicabilité → API → Dashboard
```

L’objectif principal est de produire des signaux interprétables et statistiquement exploitables tout en conservant un scope réaliste pour un projet académique avancé.

---

# 🎯 Objectifs du Projet

## Objectif académique

Démontrer la maîtrise de :

- ingestion de données multi-sources,
- NLP financier,
- feature engineering,
- validation temporelle,
- modélisation ML,
- explicabilité SHAP,
- architecture backend moderne,
- reproductibilité Docker.

## Objectif technique

Construire une architecture modulaire capable d’évoluer ultérieurement vers une plateforme professionnelle.

## Objectif fonctionnel

Produire un signal directionnel sur 4 classes :

| Classe | Description |
|---|---|
| Bullish | Hausse probable |
| Neutral | Mouvement faible / stable |
| Correction | Baisse modérée probable |
| Crush | Forte correction probable |

---

# ⚠️ Disclaimer Important

SentixPredict est un prototype académique.

Le système :

- ne constitue pas un conseiller financier,
- ne réalise aucun trading automatique,
- ne fournit aucun conseil en investissement,
- sert exclusivement à des fins éducatives, techniques et de recherche.

---

# 🏗️ Scope Officiel du MVP

Le projet est volontairement limité à un MVP réaliste afin de garantir :

- faisabilité,
- stabilité,
- cohérence méthodologique,
- qualité du pipeline,
- maintenabilité.

## Inclus dans le MVP

### Données de marché

- Yahoo Finance
- Alpha Vantage
- OHLCV
- Volume
- RSI
- MACD
- ATR
- Volatilité
- Momentum

### Sources textuelles

- Flux RSS financiers
- API FRED \(Federal Reserve Economic Data\)
- Indicateurs macroéconomiques :
  - taux d’intérêt
  - inflation
  - chômage
  - indices économiques

### NLP

- FinBERT local
- Score sentiment [-1, +1]
- Agrégation temporelle du sentiment

### Modélisation

- XGBoost (modèle principal)
- LSTM (comparatif secondaire)
- Validation walk-forward
- SHAP explainability

### Infrastructure

- FastAPI
- PostgreSQL / TimescaleDB
- Docker Compose
- MLflow
- Streamlit

---

# 🚫 Hors Scope du MVP

Les éléments suivants sont considérés comme extensions futures :

- trading algorithmique,
- exécution automatique d’ordres,
- haute fréquence,
- GEX avancé,
- options flow complexe,
- multi-cloud Kubernetes,
- architecture microservices distribuée,
- RAG financier,
- agents IA autonomes,
- prédiction intraday temps réel,
- optimisation portefeuille.

Ces éléments peuvent être documentés mais ne doivent pas complexifier le prototype principal.

---

# 🧠 Architecture Fonctionnelle

```text
┌──────────────────────────────────────────────────────────┐
│                    SOURCES DE DONNÉES                   │
├──────────────────────────────────────────────────────────┤
│ Yahoo Finance │ Alpha Vantage │ RSS │ NewsAPI │ FRED │
└──────────────────────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────┐
│                    INGESTION & ETL                      │
├──────────────────────────────────────────────────────────┤
│ Collecte │ Nettoyage │ Normalisation │ Horodatage       │
└──────────────────────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────┐
│                     ANALYSE NLP                         │
├──────────────────────────────────────────────────────────┤
│ FinBERT │ Sentiment │ Agrégation │ Fear Index           │
└──────────────────────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────┐
│                  FEATURE ENGINEERING                    │
├──────────────────────────────────────────────────────────┤
│ RSI │ MACD │ ATR │ Momentum │ Sentiment Features        │
└──────────────────────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────┐
│                       MODÉLISATION                      │
├──────────────────────────────────────────────────────────┤
│ XGBoost │ LSTM │ Soft Voting │ Walk-Forward Validation  │
└──────────────────────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────┐
│                    INTERPRÉTABILITÉ                     │
├──────────────────────────────────────────────────────────┤
│ SHAP │ Feature Importance │ Explications                │
└──────────────────────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────┐
│                    API & DASHBOARD                      │
├──────────────────────────────────────────────────────────┤
│ FastAPI │ Streamlit │ Historique │ Alertes              │
└──────────────────────────────────────────────────────────┘
```

---

# 📊 Actifs Supportés

## Validation principale

Le projet est principalement validé sur :

```text
QQQ — Invesco Nasdaq-100 ETF
```

## Architecture extensible

Le système permet l’ajout futur de :

- SPY
- AAPL
- MSFT
- NVDA

sans modification majeure de l’architecture.

---

# 🧩 Stack Technologique

| Couche | Technologie | Rôle |
|---|---|---|
| Backend API | FastAPI | API REST |
| Dashboard | Streamlit | Visualisation |
| NLP | FinBERT | Analyse de sentiment |
| ML | XGBoost / TensorFlow | Classification |
| Base de données | PostgreSQL + TimescaleDB | Séries temporelles |
| Orchestration | Airflow léger | Scheduling ETL |
| MLOps | MLflow | Tracking des expériences |
| Conteneurisation | Docker Compose | Reproductibilité |
| ORM | SQLAlchemy | Accès DB |

---

# 🧪 Pipeline NLP

Chaque texte collecté est traité localement avec FinBERT.

## Entrées

- titres d’articles,
- résumés,
- indicateurs macroéconomiques FRED.

## Sorties

| Feature | Description |
|---|---|
| sentiment_mean | Moyenne du sentiment |
| sentiment_std | Volatilité émotionnelle |
| sentiment_lag1 | Décalage temporel |
| fear_index | Niveau de peur agrégé |

Le traitement est entièrement local afin de :

- limiter les coûts,
- éviter les dépendances cloud,
- préserver la confidentialité.

---

# 📈 Modélisation Machine Learning

## Modèle principal — XGBoost

XGBoost est utilisé comme modèle principal pour :

- sa robustesse,
- son efficacité sur données tabulaires,
- sa compatibilité native avec SHAP,
- sa stabilité sur petits datasets financiers.

## Modèle secondaire — LSTM

Le LSTM sert principalement à :

- explorer les dépendances temporelles,
- comparer les performances,
- démontrer une approche séquentielle.

Le projet peut fonctionner entièrement avec XGBoost seul.

---

# 🔍 Validation Méthodologique

## Validation Walk-Forward

Le projet utilise exclusivement une validation temporelle :

```text
Train → Future Test
```

La validation croisée classique est interdite afin d’éviter le data leakage.

## Métriques Cibles

| Métrique | Seuil Minimum | Cible |
|---|---|---|
| F1 Macro | 0.52 | 0.60 |
| AUC-ROC | 0.62 | 0.70 |
| Précision Crush | 0.55 | 0.65 |
| Rappel Crush | 0.45 | 0.55 |

---

# 🧠 Interprétabilité

Chaque prédiction est accompagnée d’une explication SHAP indiquant :

- les features les plus contributrices,
- le poids du sentiment,
- les indicateurs techniques dominants,
- les facteurs expliquant la prédiction.

Cette transparence constitue un élément central du projet.

---

# 🗄️ Structure Simplifiée du Projet

```text
sentixpredict/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── final/
│
├── notebooks/
│   ├── 01_data_collection.ipynb
│   ├── 02_sentiment_analysis.ipynb
│   ├── 03_feature_engineering.ipynb
│   ├── 04_model_training.ipynb
│   └── 05_shap_analysis.ipynb
│
├── src/
│   ├── config/
│   │   └── config.py
│   │
│   ├── data/
│   │   ├── market_data.py
│   │   ├── fred_data.py
│   │   ├── rss_fetcher.py
│   │   ├── ingestion.py
│   │   └── transformation.py
│   │
│   ├── nlp/
│   │   └── sentiment.py
│   │
│   ├── features/
│   │   ├── technical.py
│   │   ├── macro.py
│   │   └── fusion.py
│   │
│   ├── models/
│   │   ├── train.py
│   │   ├── predict.py
│   │   ├── evaluate.py
│   │   └── explainer.py
│   │
│   ├── api/
│   │   └── app.py
│   │
│   ├── dashboard/
│   │   └── app.py
│   │
│   └── utils/
│       ├── logger.py
│       └── helpers.py
│
├── tests/
├── docker-compose.yml
├── requirements.txt
├── README.md
└── .env
```

---

# 🚀 Lancement du Projet

## Docker Compose

```bash
git clone -b mvp2-r https://github.com/aochi22/SentixPredict.git
cd SentixPredict
```

Créer le fichier `.env` à la racine du projet :

```dotenv
POSTGRES_USER=airflow
POSTGRES_PASSWORD=airflow
POSTGRES_DB=airflow
AIRFLOW_FERNET_KEY=1WOuGLzpdKYm8UP26vo_OJ7eTSm-_Mh6y0-lW_EOhy8=
MLFLOW_TRACKING_URI=http://mlflow:5000
```

Puis lancer :

```bash
docker compose up --build -d
```

Déclencher le pipeline dans Airflow (DAG `sentix_pipeline`) pour entraîner le modèle.

## Services

| Service | URL |
|---|---|
| FastAPI | http://localhost:8000 |
| Swagger | http://localhost:8000/docs |
| Streamlit | http://localhost:8501 |
| Airflow | http://localhost:8080 (admin / admin) |
| MLflow | http://localhost:5000 |
| PostgreSQL | localhost:5432 |

---

# 🔑 Variables d’Environnement

| Variable | Description |
|---|---|
| `POSTGRES_USER` | Utilisateur PostgreSQL |
| `POSTGRES_PASSWORD` | Mot de passe PostgreSQL |
| `POSTGRES_DB` | Nom de la base de données |
| `AIRFLOW_FERNET_KEY` | Clé de chiffrement Airflow |
| `MLFLOW_TRACKING_URI` | URI du serveur MLflow |

---

# 📌 Forces du Projet

## Points académiques forts

- pipeline complet bout-en-bout,
- NLP appliqué à la finance,
- validation temporelle correcte,
- explicabilité SHAP,
- architecture modulaire,
- reproductibilité Docker.

## Potentiel professionnel

- architecture extensible,
- séparation claire des composants,
- API REST exploitable,
- base solide pour évolution future,
- approche compatible MLOps.

---

# ⚠️ Limites Connues

Le projet reste un prototype académique.

Limitations principales :

- données publiques uniquement,
- pas de flux premium haute fréquence,
- dataset potentiellement bruité,
- risque d’overfitting financier,
- faible stabilité des signaux de marché dans le temps.

---

# 🔮 Roadmap Future

## Phase 2 — Extensions possibles

- multi-ticker avancé,
- embeddings vectoriels,
- ChromaDB,
- React frontend professionnel,
- options flow avancé,
- régimes de marché,
- monitoring drift,
- CI/CD avancé,
- déploiement cloud.

---

# 📚 Objectif Final

SentixPredict vise à démontrer qu’un système moderne combinant :

- NLP financier,
- Machine Learning,
- interprétabilité,
- architecture backend moderne,
- données macroéconomiques,

peut produire des signaux directionnels exploitables tout en restant transparent, reproductible et méthodologiquement rigoureux.

Le projet représente une base solide pour :

- un portfolio IA/FinTech avancé,
- un projet de synthèse académique,
- une démonstration technique professionnelle,
- une future plateforme d’analyse financière basée IA.

