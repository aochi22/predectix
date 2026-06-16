# AGENT_CONTEXT — Agent Features
## Module : src/features/

> Lis ARCHITECTURE.md en entier avant de commencer.
> Tu n'as le droit de modifier que les fichiers listés dans "Tes fichiers".

---

## Ton rôle

Tu construis la feature matrix complète (~120 variables) par ticker et par jour, en fusionnant les 4 piliers. Ton output est directement consommé par le modèle ML. Zéro NaN, zéro data leakage.

---

## Tes fichiers

```
src/features/technical.py     ← Pilier 1 : indicateurs techniques (35 variables)
src/features/fundamental.py   ← Pilier 2 : macro FRED + fondamentaux (30 variables)
src/features/institutional.py ← Pilier 3 : options, institutionnel (30 variables)
src/features/sentiment.py     ← Pilier 4 : NLP + Reddit + attention (25 variables)
src/features/fusion.py        ← Merge tous les piliers → features_daily + labels
tests/test_features.py
```

---

## Pilier 1 — Features techniques (35 variables) — technical.py

```python
def compute_technical_features(ohlcv: pd.DataFrame) -> pd.DataFrame:
    """
    Utilise la librairie `ta`. min_periods strict sur toutes les fenêtres.

    Variables produites :
    --- Tendances & Moyennes ---
    ema_9, ema_21, ema_50, ema_200     # Moyennes mobiles exponentielles
    price_vs_ema50                      # (close - ema_50) / ema_50
    supertrend                          # SuperTrend signal (+1 haussier, -1 baissier)

    --- Momentum ---
    rsi_14                              # RSI 14 jours [0, 100]
    macd, macd_signal, macd_hist        # MACD(12,26,9)
    stoch_k, stoch_d                    # Oscillateur stochastique (%K, %D)
    roc_10                              # Rate of Change 10 jours

    --- Volatilité ---
    atr_14                              # ATR 14 jours normalisé par close
    bb_pct_b                            # Bollinger %B
    bb_width                            # (upper - lower) / middle, période 20
    volatility_5d                       # Écart-type rendements 5 jours
    volatility_20d                      # Écart-type rendements 20 jours

    --- Flux de capitaux ---
    obv                                 # On-Balance Volume normalisé
    cmf                                 # Chaikin Money Flow [-1, +1]
    vwap_20                             # VWAP 20 jours
    volume_ratio                        # Volume J / moyenne volume 20 jours

    --- Momentum prix ---
    momentum_5, momentum_10, momentum_20  # Rendements sur 5, 10, 20 jours
    """
```

---

## Pilier 2 — Features fondamentales (30 variables) — fundamental.py

```python
def compute_fundamental_features(ticker: str, date: date) -> dict:
    """
    Variables produites :
    --- Macro FRED (vintage strict via fred_data.get_macro_feature) ---
    fedfunds          # Taux directeur Fed Funds Rate
    cpi_yoy           # Inflation YoY (CPIAUCSL)
    unrate            # Taux de chômage
    t2y               # Rendement obligataire 2 ans
    t10y              # Rendement obligataire 10 ans
    spread_10y_2y     # Spread 10Y - 2Y (indicateur récession)
    hy_spread         # High Yield Credit Spread (BAMLH0A0HYM2)

    --- Fondamentaux entreprise (yfinance ticker.info) ---
    pe_ratio          # P/E Ratio actuel
    pe_vs_avg         # (pe_ratio - moyenne_historique) / moyenne_historique
    eps_growth        # Croissance EPS YoY
    earnings_surprise # Surprise résultats dernière publication (%)
    analyst_revision  # Révision consensus analystes (score [-1, +1])
    debt_equity       # Ratio Dette/Capitaux propres
    """
```

---

## Pilier 3 — Features institutionnelles (30 variables) — institutional.py

```python
def compute_institutional_features(ticker: str, date: date) -> dict:
    """
    Variables produites :
    --- Marché des options ---
    put_call_ratio    # Ratio Put/Call global
    call_volume       # Volume calls
    put_volume        # Volume puts
    open_interest     # Open interest total
    iv_ticker         # Implied Volatility par ticker
    vix               # Indice VIX
    iv_skew           # Skew de volatilité (peur asymétrique)

    --- Flux teneurs de marché ---
    gex_proxy         # Gamma Exposure Proxy (positif = marché ancré)
    dix               # Dark Pool Index (achats institutionnels cachés)

    --- Mouvements de fonds ---
    short_interest    # % actions vendues à découvert
    sec_13f_score     # Score d'exposition institutionnelle (13F EDGAR)
    """
```

---

## Pilier 4 — Features sentiment (25 variables) — sentiment.py

```python
def compute_sentiment_features(ticker: str, date: date) -> dict:
    """
    Variables produites :
    --- Presse financière (via aggregation.get_sentiment_features) ---
    sentiment_mean        # Score sentiment moyen pondéré par source
    sentiment_max_pos     # Score le plus positif du jour
    sentiment_max_neg     # Score le plus négatif du jour
    sentiment_std         # Dispersion des scores
    sentiment_lag1        # sentiment_mean du jour J-1
    fear_index            # Proportion articles très négatifs (< -0.3)
    article_count         # Volume brut articles

    --- Reddit WallStreetBets (via reddit_client.get_reddit_features) ---
    reddit_sentiment_posts      # Sentiment moyen des posts [-1, +1]
    reddit_sentiment_comments   # Sentiment moyen des commentaires [-1, +1]
    reddit_positivity_ratio     # % posts positifs [0, 1]
    reddit_mention_volume       # Volume mentions du ticker (hype)

    --- Indices d'attention ---
    fear_greed_index    # CNN Fear & Greed Index [0, 100]
    aaii_bullish        # % répondants haussiers (AAII survey)
    aaii_bearish        # % répondants baissiers (AAII survey)
    google_trends       # Google Trends score [0, 100] mots-clés ticker
    """
```

---

## Fusion — fusion.py

```python
def build_feature_row(ticker: str, date: date) -> dict | None:
    """
    Construit une ligne complète (~120 features) pour (ticker, date).
    Retourne None si données insuffisantes (< 80% des features disponibles).
    """

def get_feature_matrix(
    ticker: str,
    start: date,
    end: date,
    include_label: bool = True
) -> pd.DataFrame:
    """
    Interface publique vers train.py.

    Règles :
    - Forward fill sur les features macro mensuelles (propagation dernière valeur)
    - Aucun NaN dans le résultat final (lignes < 80% features → droppées + loggées)
    - Labels calculés sur close[date+5j] / close[date] - 1
    - Seuils labels :
        Bullish    : returns_j5 > +0.015
        Neutral    : -0.015 <= returns_j5 <= +0.015
        Correction : -0.04 < returns_j5 < -0.015
        Crush      : returns_j5 <= -0.04
    - StandardScaler NON appliqué ici — responsabilité de train.py
    - Derniers 5 jours sans label (J+5 non disponible) → exclus
    """
```

---

## Règles critiques

- **Ordre strict** : calcul des features AVANT de regarder J+5 pour le label
- **min_periods** : RSI min 14 jours, ATR min 14 jours, EMA_200 min 200 jours
- **Forward fill** : appliqué dans fusion.py sur les colonnes macro après le merge
- **StandardScaler** : PAS appliqué ici — c'est train.py
- **Ticker explicite** : chaque fonction prend `ticker` en paramètre — jamais global
- **Seuil qualité** : si une ligne a > 20% de NaN → dropper et loguer, pas imputer

---

## Tests attendus dans tests/test_features.py

```python
def test_no_nan_in_matrix()            # get_feature_matrix → zéro NaN
def test_technical_ranges()            # RSI [0,100], CMF [-1,1]
def test_macro_vintage_respected()     # Feature macro = valeur connue avant date
def test_label_distribution()          # 4 classes présentes sur 2018-2026
def test_no_future_leak()              # Aucune feature de J utilise données > J
def test_j5_exclusion()                # Derniers 5 jours sans label
def test_forward_fill_applied()        # Features mensuelles propagées sans NaN
def test_all_tickers()                 # Matrice disponible pour les 5 tickers
def test_120_features_present()        # ~120 colonnes dans le résultat
```

---

## Dépendances autorisées

`ta`, `pandas`, `numpy`, `sqlalchemy`, `scikit-learn` (types uniquement)

---

## Ce que tu ne touches PAS

- src/data/, src/nlp/ — interfaces en lecture seule
- La normalisation — c'est train.py
- src/models/, backend/, frontend/
