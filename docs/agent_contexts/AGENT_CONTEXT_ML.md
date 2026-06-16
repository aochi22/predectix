# AGENT_CONTEXT — Agent ML
## Module : src/models/train.py + evaluate.py + predict.py

> Lis ARCHITECTURE.md en entier avant de commencer.
> Tu n'as le droit de modifier que les fichiers listés dans "Tes fichiers".

---

## Ton rôle

Tu entraînes XGBoost et LSTM en walk-forward strict sur les données réelles 2018-2026 pour les 5 tickers. Tu implémentes le soft voting, tu évalues les modèles et tu exposes la fonction de prédiction. Tu loggues tout dans MLflow.

---

## Tes fichiers

```
src/models/train.py      ← Entraînement walk-forward XGBoost + LSTM + soft voting
src/models/evaluate.py   ← Métriques, ablation study NLP on/off
src/models/predict.py    ← Interface publique de prédiction
tests/test_models.py
```

---

## Walk-forward — folds officiels (par ticker, indépendants)

```python
FOLDS = [
    {'train_end': '2021-12-31', 'test_start': '2022-01-01', 'test_end': '2022-12-31'},
    {'train_end': '2022-12-31', 'test_start': '2023-01-01', 'test_end': '2023-12-31'},
    {'train_end': '2023-12-31', 'test_start': '2024-01-01', 'test_end': '2024-12-31'},
    {'train_end': '2024-12-31', 'test_start': '2025-01-01', 'test_end': '2025-12-31'},
    {'train_end': '2025-12-31', 'test_start': '2026-01-01', 'test_end': '2026-06-07'},
]
# Fold 5 = out-of-sample final = démonstration principale
# Le walk-forward est exécuté indépendamment pour chaque ticker
```

---

## XGBoost — configuration exacte

```python
XGB_PARAMS = {
    'n_estimators':     500,
    'max_depth':        4,
    'learning_rate':    0.05,
    'subsample':        0.8,
    'colsample_bytree': 0.8,
    'objective':        'multi:softprob',
    'num_class':        4,
    'random_state':     42,
    'n_jobs':           -1,
}
# scale_pos_weight calculé par fold : n_majority / n_crush
# Alternative SMOTE si déséquilibre > 10:1 sur la classe Crush
```

---

## LSTM — configuration exacte

```python
# Fenêtre temporelle : 20 jours ouvrés
# Input : (batch, 20, n_features_pilier1)  # Pilier 1 uniquement pour le LSTM
LSTM_ARCH = {
    'units_1':    128,
    'units_2':    64,
    'dropout':    0.3,
    'dense':      32,
    'activation': 'relu',
    'output':     4,           # softmax → 4 classes
    'optimizer':  'adam',
    'lr':         0.001,
    'epochs':     50,
    'patience':   10,          # early stopping
    'batch_size': 32,
}
```

---

## Soft Voting — formule obligatoire

```python
ALPHA = None  # Optimisé sur la fenêtre de validation de chaque fold

def soft_voting(
    p_xgb: np.ndarray,   # (n_samples, 4)
    p_lstm: np.ndarray,  # (n_samples, 4)
    alpha: float         # [0.55, 0.70]
) -> np.ndarray:
    """
    P_final = alpha * P_xgboost + (1 - alpha) * P_lstm
    alpha optimisé pour maximiser F1-macro sur la validation du fold.
    """
    return alpha * p_xgb + (1 - alpha) * p_lstm
```

---

## Règle de décision signal — obligatoire

```python
def probas_to_signal(probs: dict) -> str:
    if probs['crush'] >= 0.35:         # Seuil abaissé — coût asymétrique
        return 'Crush'
    elif probs['correction'] >= 0.40:
        return 'Correction'
    else:
        return max(['bullish', 'neutral'], key=lambda k: probs[k]).capitalize()
```

---

## MLflow — ce qui doit être loggué par fold et par ticker

```python
with mlflow.start_run(run_name=f"{ticker}_fold{fold_n}"):
    mlflow.log_params({**XGB_PARAMS, 'ticker': ticker, 'fold': fold_n, 'alpha': alpha})
    mlflow.log_metrics({
        'f1_macro':        ...,
        'auc_roc':         ...,
        'recall_crush':    ...,
        'precision_crush': ...,
        'f1_crush':        ...,
    })
    mlflow.log_artifact('confusion_matrix.png')
    mlflow.xgboost.log_model(xgb_model, f'xgb_{ticker}_fold{fold_n}')
```

---

## Ablation study — obligatoire dans evaluate.py

```python
def ablation_nlp(ticker: str, fold: int) -> dict:
    """
    Entraîne deux modèles XGBoost sur le même fold :
    - Modèle A : toutes les features (~120)
    - Modèle B : sans colonnes sentiment_*, fear_*, reddit_*, aaii_*, google_trends
    Retourne {'f1_macro_with_nlp': float, 'f1_macro_without_nlp': float, 'lift': float}
    """
```

---

## predict.py — interface publique vers backend

```python
def predict(ticker: str, date: date) -> dict:
    """
    Charge le modèle Fold 5 depuis MLflow pour le ticker donné.
    Returns :
    {
        'ticker':   str,
        'date':     str,
        'signal':   str,        # 'Bullish' | 'Neutral' | 'Correction' | 'Crush'
        'probabilities': {
            'bullish':    float,
            'neutral':    float,
            'correction': float,
            'crush':      float
        },
        'shap': {
            'top_features': [
                {'feature': str, 'value': float, 'shap_value': float},
                ...  # top 5
            ]
        },
        'model_version': str,
        'confidence':    float
    }
    """
```

---

## Règles critiques

- `StandardScaler` fitté sur X_train, appliqué sur X_test — jamais l'inverse
- `RANDOM_SEED = 42` partout — `np.random.seed(42)`, `tf.random.set_seed(42)`
- Cross-validation classique **interdite**
- Le modèle Fold 5 de chaque ticker = modèle de production dans MLflow
- Un run MLflow par (ticker, fold) — pas de run global

---

## Tests attendus dans tests/test_models.py

```python
def test_no_data_leakage()         # test_start > train_end pour chaque fold
def test_scaler_fit_on_train()     # scaler.mean_ calculé sur train uniquement
def test_signal_thresholds()       # Crush si prob_crush >= 0.35
def test_soft_voting_formula()     # P_final = alpha * P_xgb + (1-alpha) * P_lstm
def test_alpha_range()             # alpha ∈ [0.55, 0.70]
def test_mlflow_run_per_ticker()   # 5 tickers × 5 folds = 25 runs MLflow
def test_predict_schema()          # predict() retourne le bon dict
def test_ablation_lift()           # ablation_nlp retourne 'lift' calculé
```

---

## Dépendances autorisées

`xgboost`, `tensorflow`, `scikit-learn`, `mlflow`, `pandas`, `numpy`, `shap` (import only), `imbalanced-learn` (SMOTE si nécessaire)

---

## Ce que tu ne touches PAS

- src/models/backtest.py et explainer.py — autres agents
- src/data/, src/nlp/, src/features/, backend/, frontend/
