# AGENT_CONTEXT — Agent Backtest
## Module : src/models/backtest.py

> Lis ARCHITECTURE.md en entier avant de commencer.
> Tu n'as le droit de modifier que les fichiers listés dans "Tes fichiers".

---

## Ton rôle

Tu implémentes le backtest financier honnête qui démontre la plus-value réelle du signal SentixPredict vs trois baselines, pour chacun des 5 tickers. C'est la section la plus importante pour convaincre un jury ou un investisseur.

---

## Tes fichiers

```
src/models/backtest.py
tests/test_models.py          (section backtest)
notebooks/05_backtest.ipynb
```

---

## Paramètres du backtest — non négociables

```python
BACKTEST_CONFIG = {
    'initial_capital':   100_000,
    'transaction_cost':  0.001,    # 0.10% par trade
    'slippage':          0.0005,   # 0.05% par exécution
    'position_size':     1.0,      # 100% du capital, pas de levier
    'allow_short':       False,    # Long only ou cash
    'risk_free_rate':    0.04,     # 4% annualisé (T-bill 2025)
    'test_period_start': '2025-01-01',
    'test_period_end':   '2026-06-07',  # Fold 5 out-of-sample uniquement
}

TICKERS = ['QQQ', 'SPY', 'AAPL', 'NVDA', 'MSFT']
```

---

## Stratégies à implémenter

```python
def strategy_sentix(
    signals: pd.DataFrame,
    prices: pd.DataFrame,
    ticker: str
) -> pd.DataFrame:
    """
    Long si signal Bullish → position longue sur le ticker.
    Cash si signal Correction ou Crush.
    Neutral → maintenir position existante (pas de transaction).
    Exécution au prix d'ouverture J+1 (pas au prix de clôture J).
    """

def strategy_buy_hold(
    prices: pd.DataFrame,
    ticker: str
) -> pd.DataFrame:
    """100% investi en permanence. Aucun signal."""

def strategy_momentum(
    prices: pd.DataFrame,
    ticker: str,
    window: int = 20
) -> pd.DataFrame:
    """Long si close > MA(window), cash sinon."""

def strategy_random(
    prices: pd.DataFrame,
    ticker: str,
    class_dist: dict,
    seed: int = 42
) -> pd.DataFrame:
    """
    Signal aléatoire calibré sur la distribution réelle des classes.
    Seed=42 obligatoire pour reproductibilité.
    """
```

---

## Métriques à calculer pour chaque stratégie et chaque ticker

```python
def compute_metrics(returns: pd.Series, config: dict) -> dict:
    """
    Returns :
    {
        'total_return':      float,   # rendement cumulé sur la période
        'annualized_return': float,   # rendement annualisé
        'sharpe_ratio':      float,   # (ret - rf) / std, annualisé
        'max_drawdown':      float,   # valeur négative, pire perte pic→creux
        'calmar_ratio':      float,   # annualized_return / abs(max_drawdown)
        'win_rate':          float,   # % de trades avec rendement positif
        'n_trades':          int,     # nombre total de changements de position
        'avg_trade_return':  float,   # rendement moyen par trade
    }
    """
```

---

## Analyse des 5 événements réels — obligatoire

```python
EVENTS = [
    {'date': '2025-02-01', 'name': 'Correction marché Q1 2025'},
    {'date': '2025-06-15', 'name': 'Données macro été 2025'},
    {'date': '2025-10-01', 'name': 'Volatilité Q4 2025'},
    {'date': '2026-01-15', 'name': 'Début 2026 — incertitude macro'},
    {'date': '2026-04-01', 'name': 'Signal Q2 2026'},
]

def analyze_event(
    event: dict,
    ticker: str,
    signals: pd.DataFrame,
    prices: pd.DataFrame,
    window_days: int = 10
) -> dict:
    """
    Pour chaque événement :
    - Signal prédit J-2, J-1, J, J+1
    - Rendement réalisé J+5
    - Comparaison signal vs réalité
    """
```

---

## Format de sortie — pour le backend

```python
def get_backtest_summary(ticker: str) -> dict:
    """
    Interface publique vers backend/app/routers/backtest.py
    Returns :
    {
        'ticker': str,
        'period': {'start': str, 'end': str},
        'strategies': [
            {
                'name':           str,
                'total_return':   float,
                'sharpe_ratio':   float,
                'max_drawdown':   float,
                'win_rate':       float | None,
                'n_trades':       int,
            },
            ...   # 4 stratégies
        ],
        'ablation': {
            'f1_with_nlp':    float,
            'f1_without_nlp': float,
            'lift':           float,
        }
    }
    """
```

---

## Règles critiques

- Backtest **uniquement sur Fold 5** (2025-2026) — jamais sur le train
- Exécution au prix **ouverture J+1** — pas clôture J (évite look-ahead intraday)
- Coût de transaction appliqué à **chaque changement de position**
- Slippage appliqué au prix d'exécution
- Résultats sauvegardés comme artifacts MLflow du run Fold 5
- `RANDOM_SEED = 42` pour strategy_random

---

## Tests attendus

```python
def test_transaction_costs_applied()    # P&L réduit vs sans coûts
def test_execution_next_day_open()      # Signal J → exécution open J+1
def test_random_baseline_seeded()       # Résultat identique avec seed=42
def test_metrics_all_present()          # Toutes les métriques présentes
def test_all_tickers_covered()          # 5 tickers dans le summary
def test_no_lookahead_in_backtest()     # Signal J n'utilise pas close J
```

---

## Dépendances autorisées

`pandas`, `numpy`, `mlflow`, `matplotlib`, `scipy`

---

## Ce que tu ne touches PAS

- src/models/train.py, evaluate.py, predict.py, explainer.py
- Tout le reste du projet
