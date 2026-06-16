# PRODUCT_VISION.md — SentixPredict
## Document de vision produit — Référence de contenu

> Ce document décrit la vision complète du produit SentixPredict :
> architecture des données, features, modélisation ML et stack technique.
>
> **Usage** : référence de contenu pour enrichir les fichiers opérationnels.
> Ce document n'est PAS destiné aux agents IA — utiliser ARCHITECTURE.md et
> les AGENT_CONTEXT_*.md pour le développement.
>
> **Ne pas modifier** — document source de référence.

---

# Contexte Général du Projet : SentixPredict (Version Preprod Locale)

## 1. Objectif du Projet & Périmètre

- **Mission principale** : Démontrer la valeur ajoutée de l'intégration de données textuelles massives (NLP) combinées aux indicateurs financiers traditionnels pour anticiper les mouvements de marché.
- **Cible algorithmique** : Prédire la direction du marché à court terme, sur un horizon J+5.
- **Classes de prédiction (4)** :
  - `Bullish` (Haussier)
  - `Neutral` (Neutre / Stagnation)
  - `Correction` (Baissier modéré)
  - `Crush` (Baisse historique / Krach - classe rare à fort enjeu)
- **Univers d'actifs (Multi-ticker)** : QQQ, SPY, AAPL, NVDA, MSFT

---

## 2. Architecture des Données (La Matrice des 120 Variables)

Le pipeline fusionne ~120 features synchronisées en horodatage strict UTC.
Fréquences mixtes gérées par forward fill (dernière valeur connue propagée).

### Pilier 1 : Données de Marché & Indicateurs Techniques (35 variables)
- **Prix de base** : Open, High, Low, Close, Volume (yfinance)
- **Tendances & Moyennes** : EMA (9, 21, 50, 200), Écart à la moyenne, SuperTrend
- **Momentum** : RSI (14j), MACD (ligne, signal, histogramme), Stochastique (%K, %D), ROC
- **Volatilité** : ATR (14j), Bollinger (%B, largeur), Volatilité historique (5j et 20j)
- **Flux de capitaux** : OBV, CMF, VWAP (20j)

### Pilier 2 : Données Fondamentales & Macroéconomie FRED (30 variables)
- **Macro FRED** : Fed Funds Rate, CPI, Chômage, Rendements 2Y et 10Y
- **Spreads** : Courbe 10Y-2Y, High Yield Credit Spread
- **Fondamentaux** : P/E Ratio vs historique, EPS Growth, Surprise résultats,
  Révisions analystes, Ratio Dette/Capitaux propres

### Pilier 3 : Données Institutionnelles & Structure de Marché (30 variables)
- **Options** : Put/Call Ratio (global + par ticker), Volume Calls vs Puts, Open Interest
- **Volatilité implicite** : VIX, Skew de volatilité, IV par ticker
- **Flux teneurs de marché** : GEX Proxy, Dark Pool Index (DIX)
- **Mouvements de fonds** : Short Interest, SEC 13F trimestriels

### Pilier 4 : Données Textuelles, Sentiment & Attention (25 variables)
- **Presse financière (Reuters, CNBC, RSS)** : sentiment moyen, score max positif,
  score max négatif, volume articles
- **Reddit WallStreetBets (PRAW)** : sentiment posts, sentiment commentaires,
  ratio positivité, volume mentions ticker (hype)
- **Indices d'opinion** : Fear & Greed Index, AAII (% Haussiers / % Baissiers),
  Google Trends sur mots-clés financiers

---

## 3. Traitement NLP & Stratégie de Stockage

FinBERT (fine-tuné finance) génère deux outputs à l'ingestion :
1. **Score de sentiment** [-1, +1] → PostgreSQL (matrice 120 features)
2. **Embedding vectoriel** → ChromaDB (recherche sémantique UI, regroupement thématique)

Les textes bruts ne sont pas conservés à long terme.

---

## 4. Cœur Algorithmique & Modélisation ML

### Ensemble Learning — Soft Voting
- **XGBoost** : modèle tabulaire, snapshot jour J, interactions non-linéaires
- **LSTM** : séquences 20 jours ouvrés, chronologie et tendances prix
- **Fusion** : P_final = α × P_xgboost + (1-α) × P_lstm, α ∈ [0.55, 0.70]

### Explicabilité
- TreeSHAP uniquement (LIME écarté — performance et cohérence théorique)
- Décomposition par feature ET par pilier

### Validation
- Walk-forward expanding window
- Entraînement 2018-2025 / Test 2026
- Interdiction stricte look-ahead bias

---

## 5. Stack Technique (Preprod Locale)

| Composant | Technologie |
|---|---|
| Orchestration ETL | Apache Airflow (DAGs quotidiens) |
| Base relationnelle | PostgreSQL + TimescaleDB |
| Base vectorielle | ChromaDB |
| Backend | FastAPI |
| Frontend | React |
| MLOps tracking | MLflow |
| MLOps versioning | DVC (Data Version Control) |
| Infrastructure | Docker Compose (7 services) |
| Commandes | Makefile (make up, make test, make bootstrap) |

---

*PRODUCT_VISION.md — Document source — Ne pas modifier*
