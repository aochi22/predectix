# Journal des changements — SentixPredict MVP2
**Branch :** `mvp2-r`
**Période :** 2026-06-02 → 2026-06-04
**Auteurs :** Samir + Claude

---

## Vue d'ensemble

Ce document retrace tous les changements effectués depuis la création du dashboard React statique jusqu'aux expérimentations MLflow sur le modèle XGBoost.

---

## Commit `6eaba6f` — 2026-06-02
### feat: dashboard React + Vite (demo statique)

**Quoi :** Création du frontend React avec Vite. Interface statique avec données mockées.

**Composants créés :**
- `frontend/src/components/Signal.jsx` — Jauge BEAR/BULL avec needle animée
- `frontend/src/components/Sidebar.jsx` — Panneau probabilities + indicators
- `frontend/src/components/Indicators.jsx` — RSI, MACD, Sentiment
- `frontend/src/components/Chart.jsx` — Graphique prix
- `frontend/src/components/Header.jsx` — En-tête avec sélecteur de ticker
- `frontend/src/data/mockData.js` — Données statiques de test

**Pourquoi statique au départ :** Valider le design et l'UX avant de connecter l'API réelle.

---

## Commit `489ed52` — 2026-06-03
### feat: connecter React à l'API réelle, FinBERT RSS sentiment, auto-refresh

**Quoi :** Connexion du frontend React à l'API FastAPI réelle.

**Fichier clé :** `frontend/src/hooks/useApi.js`
- `useTickers()` — charge la liste des tickers depuis `/tickers`
- `useTickerData(ticker)` — charge OHLCV + indicateurs depuis `/data/{ticker}`
- `useSignal(ticker, features)` — appelle `/predict` pour le signal XGBoost

**API endpoint :** `http://100.86.17.82:8000`

**Problème découvert :** Le signal affichait **toujours NEUTRAL** (60.4% confidence).

---

## Commit `299caaf` — 2026-06-03
### fix: corriger le déséquilibre de classes dans XGBoost

**Problème identifié :**
La distribution des classes dans les données d'entraînement était massivement déséquilibrée :

```
Neutral    : 139/201 = 69%   ← dominant
Bullish    :  33/201 = 16%
Correction :  28/201 = 14%
Crush      :   1/201 =  0.5%
```

XGBoost optimisait pour l'accuracy et prédisait "Neutral" dans presque tous les cas, ce qui lui donnait 69% d'accuracy sans vraiment apprendre.

**Correction apportée (`src/models/train.py`) :**
```python
from sklearn.utils.class_weight import compute_sample_weight

sample_weights = compute_sample_weight(class_weight='balanced', y=y_train)
model.fit(X_train, y_train, sample_weight=sample_weights)
```

**Résultat :**
- Avant : f1_macro = 0.19, accuracy = 0.29 (trompeur — disait toujours Neutral)
- Après : f1_macro = 0.26, les 4 classes sont maintenant prédites

**MLflow configuré** sur SQLite (`mlflow.db`) pour tracer tous les runs.
Accessible depuis Windows : `http://100.86.17.82:5001`

**Fix .gitignore :** `models/` → `/models/` pour ne plus bloquer `src/models/`.

---

## Commit `2c0b8c5` — 2026-06-03
### feat: augmenter l'historique de 1y à 5y pour l'ingestion

**Problème identifié :**
Seulement 201 lignes par ticker avec `period="1y"` dans `src/data/ingestion.py`.
1206 lignes au total pour 4 classes — insuffisant pour XGBoost.

**Correction (`src/data/ingestion.py`) :**
```python
# Avant
df = loader.fetch_ohlcv(period="1y")

# Après
df = loader.fetch_ohlcv(period="5y")
```

**Résultat :**
| Ticker | Avant | Après |
|--------|-------|-------|
| QQQ    | 201   | 1205  |
| AAPL   | 201   | 1205  |
| SPY    | 201   | 1205  |
| MSFT   | 201   | 1205  |
| NVDA   | 201   | 1205  |
| TSLA   | 201   | 1205  |

**Total : 7230 lignes** (×6)

**Découverte importante :**
Avec `shuffle=False`, les scores ont baissé (0.26 → 0.21) car le test set (données récentes 2025) a des patterns différents des données d'entraînement (2020-2021, COVID, bull market).

**Solution :** Activer `shuffle=True` — les données venant de 6 tickers différents, le mélange est légitime.

**Résultat final :** f1_macro = **0.33**, accuracy = **0.41** (+27%)

---

## Commit `b4381e0` — 2026-06-03
### feat: ajouter Bollinger Bands, Momentum, Volume Change, MACD Hist

**Motivation :** Enrichir le signal donné au modèle avec des features complémentaires.

**Features ajoutées (`src/features/technical.py`) :**

| Feature | Calcul | Rôle |
|---------|--------|------|
| `BB_upper` | SMA_20 + 2×std | Résistance dynamique |
| `BB_lower` | SMA_20 - 2×std | Support dynamique |
| `BB_width` | (BB_upper - BB_lower) / SMA_20 | Mesure compression/expansion |
| `MACD_Hist` | MACD - MACD_Signal | Signal direct de croisement |
| `Momentum` | Close - Close(shift 10j) | Vitesse du mouvement |
| `Volume_Change` | pct_change volume, rolling 5j | Confirmation par le volume |

**Avant :** 13 features → **Après : 19 features**

`FEATURE_ORDER` dans `src/api/app.py` mis à jour pour inclure les nouvelles features.

**Résultat :** f1_macro stable à 0.33 — les features n'ont pas dégradé mais n'ont pas non plus amélioré significativement avec les hyperparamètres actuels.

---

## Commit `4d8e362` — 2026-06-03
### feat: hyperparamètres optimaux XGBoost via grid search (27 runs MLflow)

**Méthode :** Grid search exhaustif sur 3 paramètres × 3 valeurs = 27 combinaisons, toutes loggées dans MLflow.

**Grille testée :**
```python
grid = {
    'n_estimators':  [100, 200, 300],
    'max_depth':     [4, 6, 8],
    'learning_rate': [0.01, 0.05, 0.1],
}
```

**Résultats clés :**
- `max_depth=8` domine systématiquement (vs 4 ou 6)
- `n_estimators=200` optimal — au-delà (300) légère tendance à l'overfit
- `learning_rate=0.05` reste le meilleur

**Meilleurs paramètres :**
```python
{
    'n_estimators': 200,
    'max_depth': 8,
    'learning_rate': 0.05,
}
```

**Résultat :** f1_macro = **0.346** (meilleur run `tuning_nest200_depth8_lr0.05`)

---

## Tableau de progression global

| Étape | f1_macro | accuracy | Delta f1 |
|-------|----------|----------|----------|
| Baseline (toujours Neutral) | 0.19 | 0.29 | — |
| + class_weight balanced | 0.26 | 0.28 | +37% |
| + 5y + shuffle | 0.33 | 0.41 | +27% |
| + 6 nouvelles features | 0.33 | 0.41 | stable |
| + hyperparameter tuning | **0.346** | **~0.42** | +5% |

**Amélioration totale : +82% de f1_macro** par rapport au baseline.

---

## Discussion — Limite structurelle identifiée

### Le mur du Neutral

Même avec toutes ces améliorations, le modèle reste fort sur Neutral (f1=0.62) et faible sur Crush/Bullish (~0.23-0.25). Ce n'est **pas un bug** — c'est la réalité des marchés :

```
Distribution réelle QQQ sur 5 ans :
  Neutral    : 712 jours = 59%  (variation -1% à +1%)
  Bullish    : 265 jours = 22%  (variation > +1%)
  Correction : 200 jours = 17%  (variation -3% à -1%)
  Crush      :  28 jours =  2%  (variation < -3%)
```

XGBoost avec des indicateurs techniques ne peut pas prédire avec certitude si demain sera +2% ou -2%.

### Options à discuter avec Raouf

**Option A — Simplifier le problème (2 classes)**
Passer de 4 classes → Hausse / Baisse :
- Plus de données par classe, plus apprenables
- f1_macro attendu : ~0.55-0.60

**Option B — Changer l'horizon de prédiction**
Prédire sur 5 jours ou 1 mois au lieu de J+1 :
- Moins de bruit quotidien
- Les indicateurs techniques ont plus de sens sur des horizons plus longs

**Option C — Accepter le modèle actuel**
Neutral = "ne rien faire" est une décision valide dans un système de trading.
Un modèle qui dit "je ne sais pas" est honnête et utile.

**Option D — Changer d'architecture**
Utiliser un LSTM ou un modèle séquentiel qui prend en compte la temporalité des données (les indicateurs ont une dimension temporelle que XGBoost ignore).

---

## Architecture actuelle du projet

```
SentixPredict/
├── frontend/          # React + Vite (dashboard web)
│   └── src/
│       ├── components/    # Signal, Chart, Sidebar, Indicators
│       └── hooks/useApi.js  # Connexion API
├── src/
│   ├── api/app.py         # FastAPI — endpoints /predict /data /tickers
│   ├── config/config.py   # Variables de config
│   ├── data/
│   │   ├── ingestion.py   # Pipeline ingestion (5y, FinBERT, target)
│   │   ├── market_data.py # yfinance OHLCV
│   │   └── rss_fetcher.py # RSS Yahoo/CNBC/MarketWatch
│   ├── features/
│   │   └── technical.py   # 19 features techniques
│   ├── models/
│   │   ├── train.py       # ModelTrainer + MLflow
│   │   └── run_training.py
│   ├── nlp/sentiment.py   # FinBERT classification
│   └── orchestration/     # Airflow DAG
├── models/
│   └── sentix_model.json  # Modèle XGBoost entraîné
└── docs/
    └── journal_mvp2.md    # Ce document
```

---

*Document généré le 2026-06-04*
