# AGENT_CONTEXT — Agent SHAP
## Module : src/models/explainer.py

> Lis ARCHITECTURE.md en entier avant de commencer.
> Tu n'as le droit de modifier que les fichiers listés dans "Tes fichiers".

---

## Ton rôle

Tu génères les explications SHAP pour chaque prédiction, par ticker et par pilier. Tu prépares les données d'interprétabilité consommées par le backend et l'UI. TreeSHAP uniquement — LIME est écarté.

---

## Tes fichiers

```
src/models/explainer.py
tests/test_models.py    (section shap)
```

---

## Ce que tu dois produire

### Explication par prédiction (locale)

```python
def explain_prediction(
    model,                     # XGBoost model chargé depuis MLflow
    feature_row: pd.Series,    # Une ligne de features_daily (~120 colonnes)
    feature_names: list[str],
    top_n: int = 5
) -> dict:
    """
    Utilise shap.TreeExplainer — pas shap.Explainer générique.
    SHAP values calculées pour la classe prédite uniquement.

    Returns :
    {
        'top_features': [
            {
                'feature':    str,    # nom de la colonne
                'value':      float,  # valeur réelle de la feature
                'shap_value': float,  # contribution (+ vers Bullish, - vers Crush)
                'pillar':     str,    # 'market' | 'fundamental' | 'institutional' | 'sentiment'
            },
            ...  # top_n features triées par |shap_value| décroissant
        ],
        'pillar_contribution': {
            'market':        float,  # somme |shap| features Pilier 1
            'fundamental':   float,  # somme |shap| features Pilier 2
            'institutional': float,  # somme |shap| features Pilier 3
            'sentiment':     float,  # somme |shap| features Pilier 4
        },
        'base_value':      float,    # expected value SHAP
        'predicted_class': str,
    }
    """
```

### Mapping feature → pilier — obligatoire

```python
PILLAR_MAP = {
    # Pilier 1 — Marché
    'market': [
        'ema_9', 'ema_21', 'ema_50', 'ema_200', 'price_vs_ema50', 'supertrend',
        'rsi_14', 'macd', 'macd_signal', 'macd_hist', 'stoch_k', 'stoch_d', 'roc_10',
        'atr_14', 'bb_pct_b', 'bb_width', 'volatility_5d', 'volatility_20d',
        'obv', 'cmf', 'vwap_20', 'volume_ratio',
        'momentum_5', 'momentum_10', 'momentum_20',
    ],
    # Pilier 2 — Fondamentaux
    'fundamental': [
        'fedfunds', 'cpi_yoy', 'unrate', 't2y', 't10y', 'spread_10y_2y', 'hy_spread',
        'pe_ratio', 'pe_vs_avg', 'eps_growth', 'earnings_surprise',
        'analyst_revision', 'debt_equity',
    ],
    # Pilier 3 — Institutionnel
    'institutional': [
        'put_call_ratio', 'call_volume', 'put_volume', 'open_interest',
        'iv_ticker', 'vix', 'iv_skew', 'gex_proxy', 'dix',
        'short_interest', 'sec_13f_score',
    ],
    # Pilier 4 — Sentiment NLP
    'sentiment': [
        'sentiment_mean', 'sentiment_max_pos', 'sentiment_max_neg',
        'sentiment_std', 'sentiment_lag1', 'fear_index', 'article_count',
        'reddit_sentiment_posts', 'reddit_sentiment_comments',
        'reddit_positivity_ratio', 'reddit_mention_volume',
        'fear_greed_index', 'aaii_bullish', 'aaii_bearish', 'google_trends',
    ],
}

def get_pillar(feature_name: str) -> str:
    """Retourne le pilier d'une feature. 'unknown' si non trouvé."""
    for pillar, features in PILLAR_MAP.items():
        if feature_name in features:
            return pillar
    return 'unknown'
```

### Explication globale (dataset complet)

```python
def explain_global(
    model,
    X: pd.DataFrame,
    feature_names: list[str]
) -> dict:
    """
    Feature importance globale sur le dataset de test.
    Returns :
    {
        'global_importance': [
            {'feature': str, 'mean_abs_shap': float, 'pillar': str},
            ...  # toutes les features triées par importance
        ],
        'pillar_importance': {
            'market':        float,  # % contribution relative
            'fundamental':   float,
            'institutional': float,
            'sentiment':     float,
        }
    }
    """
```

### Sérialisation pour DB

```python
def shap_to_json(explanation: dict) -> str:
    """
    Sérialise en JSON propre pour stockage dans predictions.shap_json.
    Vérifie que json.loads(result) fonctionne sans transformation.
    Arrondit les floats à 4 décimales.
    """
```

---

## Règles critiques

- `shap.TreeExplainer` obligatoire pour XGBoost — pas `shap.Explainer` générique
- SHAP values calculées pour la **classe prédite** uniquement
- `top_n = 5` par défaut — l'UI affiche 5 features maximum
- `pillar_contribution` normalisé : somme = 1.0 (proportions relatives)
- JSON en DB doit être parseable par `json.loads()` sans transformation
- Floats arrondis à 4 décimales dans le JSON

---

## Tests attendus dans tests/test_models.py (section shap)

```python
def test_shap_sum_approx_prediction()  # sum(shap_values) + base ≈ model output (±0.01)
def test_top_n_sorted()                # features triées par |shap_value| décroissant
def test_pillar_contribution_sums_1()  # somme pillar_contribution ≈ 1.0
def test_json_serializable()           # shap_to_json() → json.loads() sans erreur
def test_feature_names_match()         # noms features == colonnes features_daily
def test_pillar_map_coverage()         # toutes les features dans PILLAR_MAP
def test_pillar_assignment()           # get_pillar('rsi_14') == 'market'
```

---

## Dépendances autorisées

`shap`, `xgboost`, `pandas`, `numpy`, `json`

---

## Ce que tu ne touches PAS

- src/models/train.py, evaluate.py, predict.py, backtest.py
- Tout le reste du projet
