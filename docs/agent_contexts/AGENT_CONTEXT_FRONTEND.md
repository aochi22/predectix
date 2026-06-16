# AGENT_CONTEXT — Agent Frontend
## Module : frontend/

> Lis ARCHITECTURE.md en entier avant de commencer.
> Tu n'as le droit de modifier que les fichiers listés dans "Tes fichiers".

---

## Ton rôle

Tu construis le dashboard React destiné à un investisseur non technique. L'UI doit être claire, professionnelle et rassurante. Chaque information affichée doit répondre à une seule question : "est-ce que je devrais être inquiet ?"

---

## Tes fichiers

```
frontend/src/pages/Dashboard.tsx
frontend/src/pages/History.tsx
frontend/src/pages/Backtest.tsx
frontend/src/pages/News.tsx              ← NOUVEAU : recherche sémantique news
frontend/src/components/SignalCard.tsx
frontend/src/components/ProbabilityBar.tsx
frontend/src/components/ShapWaterfall.tsx
frontend/src/components/PillarChart.tsx  ← NOUVEAU : contribution par pilier
frontend/src/components/PerformanceChart.tsx
frontend/src/components/BacktestTable.tsx
frontend/src/components/TickerSelector.tsx  ← NOUVEAU : sélecteur 5 tickers
frontend/src/components/NewsSearch.tsx   ← NOUVEAU : recherche sémantique
frontend/src/hooks/useSignal.ts
frontend/src/hooks/useHistory.ts
frontend/src/hooks/useBacktest.ts
frontend/src/hooks/useNews.ts            ← NOUVEAU
frontend/src/api/client.ts
frontend/src/types/index.ts
frontend/package.json
frontend/vite.config.ts
frontend/tsconfig.json
frontend/Dockerfile
```

---

## Types TypeScript — frontend/src/types/index.ts

```typescript
export interface ShapFeature {
  feature:    string
  value:      number
  shap_value: number
  pillar:     'market' | 'fundamental' | 'institutional' | 'sentiment'
}

export interface Probabilities {
  bullish:    number
  neutral:    number
  correction: number
  crush:      number
}

export interface PillarContribution {
  market:        number
  fundamental:   number
  institutional: number
  sentiment:     number
}

export type SignalType = 'Bullish' | 'Neutral' | 'Correction' | 'Crush'

export type TickerType = 'QQQ' | 'SPY' | 'AAPL' | 'NVDA' | 'MSFT'

export interface SignalResponse {
  ticker:        TickerType
  date:          string
  signal:        SignalType
  probabilities: Probabilities
  confidence:    number
  shap: {
    top_features:        ShapFeature[]
    pillar_contribution: PillarContribution
  }
  model_version: string
}

export interface StrategyResult {
  name:         string
  total_return: number
  sharpe_ratio: number
  max_drawdown: number
  win_rate:     number | null
  n_trades:     number
}

export interface AblationResult {
  f1_with_nlp:    number
  f1_without_nlp: number
  lift:           number
}

export interface BacktestSummary {
  ticker:     TickerType
  period:     { start: string; end: string }
  strategies: StrategyResult[]
  ablation:   AblationResult
}

export interface NewsArticle {
  article_id:      string
  title:           string
  source:          string
  sentiment_score: number
  date:            string
  ticker_mentions: string[]
}
```

---

## Client API — frontend/src/api/client.ts

```typescript
import axios from 'axios'
import type { SignalResponse, BacktestSummary, NewsArticle, TickerType } from '../types'

const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export const api = axios.create({ baseURL: API_BASE, timeout: 10_000 })

export const endpoints = {
  signalLatest: (ticker: TickerType) =>
    api.get<SignalResponse>('/api/signal/latest', { params: { ticker } }),

  predict: (ticker: TickerType, date: string) =>
    api.get<SignalResponse>('/api/predict', { params: { ticker, date } }),

  history: (ticker: TickerType, days: number) =>
    api.get<SignalResponse[]>('/api/history', { params: { ticker, days } }),

  backtest: (ticker: TickerType) =>
    api.get<BacktestSummary>('/api/backtest/summary', { params: { ticker } }),

  newsSearch: (query: string, n: number = 5) =>
    api.get<{ results: NewsArticle[] }>('/api/news/search', { params: { query, n } }),

  newsLatest: (ticker: TickerType, days: number = 7) =>
    api.get<{ results: NewsArticle[] }>('/api/news/latest', { params: { ticker, days } }),

  health: () => api.get('/api/health'),
}
```

---

## Composants — description et règles

### TickerSelector.tsx
- Sélecteur parmi les 5 tickers : QQQ · SPY · AAPL · NVDA · MSFT
- Boutons horizontaux, ticker actif surligné
- Changement de ticker → rechargement de toutes les données de la page
- QQQ sélectionné par défaut

### SignalCard.tsx
- Signal en grand (48px+), couleur selon type :
  - Bullish    → `text-green-500 bg-green-50`
  - Neutral    → `text-gray-500 bg-gray-50`
  - Correction → `text-orange-500 bg-orange-50`
  - Crush      → `text-red-600 bg-red-50`
- Confidence en % sous le signal
- Ticker + date en sous-titre

### ProbabilityBar.tsx
- 4 barres horizontales proportionnelles
- Couleur cohérente avec SignalCard
- Classe prédite légèrement plus épaisse
- % affiché à droite

### ShapWaterfall.tsx
- Barres horizontales : vertes si `shap_value > 0`, rouges sinon
- Nom feature à gauche, valeur réelle entre parenthèses
- Valeur SHAP à droite avec flèche ↑ ou ↓
- Badge pilier coloré à côté de chaque feature :
  - market → bleu
  - fundamental → orange
  - institutional → violet
  - sentiment → vert
- Utilise `recharts` BarChart horizontal

### PillarChart.tsx — NOUVEAU
- Graphique en donut (Recharts PieChart) : 4 segments = 4 piliers
- Couleurs : market=bleu, fundamental=orange, institutional=violet, sentiment=vert
- Légende sous le donut : nom pilier + % contribution
- Titre : "Quelles données ont influencé ce signal ?"

### NewsSearch.tsx — NOUVEAU
- Input texte : "Rechercher des actualités similaires..."
- Bouton Rechercher
- Affiche max 5 résultats : titre + source + date + badge sentiment coloré
- Badge sentiment : vert si score > 0.1, rouge si < -0.1, gris sinon

### PerformanceChart.tsx
- LineChart recharts : SentixPredict vs Buy&Hold
- Tooltip au hover avec les deux valeurs
- Axe Y en %

### BacktestTable.tsx
- 5 colonnes : Stratégie / Rendement / Sharpe / Drawdown / Win Rate
- Ligne SentixPredict en gras
- Valeurs négatives en rouge, positives en vert
- Section ablation sous le tableau :
  - "Apport du NLP : +X% de F1-score vs sans analyse de texte"

---

## Pages

### Dashboard.tsx — page principale

```
TickerSelector (en haut)
├── Zone 1 : SignalCard + ProbabilityBar
├── Zone 2 : ShapWaterfall (gauche) + PillarChart (droite)
└── Zone 3 : PerformanceChart mini (30 derniers jours)
```

### History.tsx
- TickerSelector
- Table : Date / Signal / Confiance / Rendement réalisé
- Rendement coloré vert/rouge
- Indicateur : "X signaux corrects sur 30"

### Backtest.tsx
- TickerSelector
- BacktestTable complète
- PerformanceChart sur toute la largeur
- Section ablation NLP visible

### News.tsx — NOUVEAU
- TickerSelector
- NewsSearch (recherche sémantique)
- Liste news récentes du ticker (7 derniers jours)
- Badge sentiment sur chaque article

---

## Hooks React Query

```typescript
// useSignal.ts
export const useSignal = (ticker: TickerType) =>
  useQuery({
    queryKey:  ['signal', ticker],
    queryFn:   () => endpoints.signalLatest(ticker).then(r => r.data),
    staleTime: 1000 * 60 * 60,   // 1 heure
    retry:     2,
  })

// Même pattern pour useHistory, useBacktest, useNews
```

---

## Règles critiques

- **TypeScript strict** : `"strict": true` — zéro `any`
- **Zéro accès DB** — tout passe par `api/client.ts`
- **Zéro logique métier** — calculs dans le backend uniquement
- **Ticker dans l'URL** : `/dashboard?ticker=QQQ` — synchronisé avec TickerSelector
- **Skeleton loaders** pendant les fetches — pas de spinner générique
- **Gestion offline** : message clair si API down, pas de crash
- **Responsive** : mobile-first, utilisable sur tablette
- `VITE_API_URL` dans `.env` — jamais hardcodé

---

## package.json — dépendances exactes

```json
{
  "dependencies": {
    "react":               "^18.3.0",
    "react-dom":           "^18.3.0",
    "react-router-dom":    "^6.23.0",
    "@tanstack/react-query": "^5.40.0",
    "axios":               "^1.7.0",
    "recharts":            "^2.12.0",
    "tailwindcss":         "^3.4.0"
  },
  "devDependencies": {
    "typescript":          "^5.4.0",
    "vite":                "^5.2.0",
    "@types/react":        "^18.3.0",
    "@vitejs/plugin-react":"^4.3.0"
  }
}
```

---

## Tests attendus dans tests/test_frontend.py

```python
def test_dashboard_loads()
def test_ticker_selector_5_options()     # 5 tickers présents
def test_signal_color_bullish()          # Couleur verte si Bullish
def test_shap_waterfall_5_bars()         # 5 features dans le waterfall
def test_pillar_chart_4_segments()       # 4 piliers dans le donut
def test_news_search_functional()        # Input + résultats s'affichent
def test_api_error_handled()             # Message clair si API down
def test_ticker_change_reloads_data()    # Changement ticker → nouvelles données
```

---

## Dépendances autorisées

React, TypeScript, Vite, TailwindCSS, Axios, Recharts, @tanstack/react-query, react-router-dom

---

## Ce que tu ne touches PAS

- `src/` pipeline ML — jamais
- `backend/` — HTTP uniquement
- La base de données — jamais directement
- ChromaDB — via `/api/news/search` uniquement
