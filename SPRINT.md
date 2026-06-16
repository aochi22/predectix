# SPRINT.md — SentixPredict
## Plan de livraison sur 5 semaines — 10 agents IA

> Document de coordination Tech Lead.
> Mis à jour à chaque fin de semaine.

---

## Équipe d'agents

| Agent | Module | Outil recommandé |
|---|---|---|
| Agent ETL | `src/data/` | ChatGPT o3 ou Claude |
| Agent NLP | `src/nlp/` | Claude |
| Agent Features | `src/features/` | ChatGPT o3 |
| Agent ML | `src/models/train + evaluate + predict` | Claude |
| Agent Backtest | `src/models/backtest.py` | ChatGPT o3 |
| Agent SHAP | `src/models/explainer.py` | Claude |
| Agent API | `backend/` | Gemini 2.5 Pro |
| Agent Frontend | `frontend/` | Claude |
| Agent DevOps | `docker-compose + nginx + dags` | Gemini 2.5 Pro |
| Tech Lead (toi) | Intégration + tests E2E | — |

---

## Règles de livraison

- Un agent livre son module → Tech Lead valide les tests → merge sur `main`
- Aucun merge sans tests verts
- Les agents travaillent en parallèle uniquement quand leurs dépendances sont satisfaites
- `tests/test_integration.py` est écrit par le Tech Lead uniquement
- Chaque fin de semaine : `docker compose up` doit démarrer sans erreur

---

## Semaine 1 — Fondations infrastructure + données

**Objectif : PostgreSQL peuplé, Docker Compose opérationnel**

| Tâche | Agent | Livrable | Critère de validation |
|---|---|---|---|
| `docker-compose.yml` complet | Agent DevOps | 6 services up | `docker compose ps` → tous healthy |
| `nginx/nginx.conf` | Agent DevOps | Reverse proxy fonctionnel | `/api/health` accessible sur :80 |
| `scripts/init_db.sql` | Agent DevOps | 6 tables créées | `\dt` dans psql |
| `.env.example` + `.gitignore` + `Makefile` | Agent DevOps | Onboarding documenté | `make up` fonctionne |
| `src/config/config.py` | Tech Lead | Constantes + RANDOM_SEED=42 | Import sans erreur |
| `src/utils/logger.py` | Tech Lead | Logger structuré | Log visible dans Docker |
| `src/data/market_data.py` | Agent ETL | yfinance → PostgreSQL | `test_ohlcv_no_gaps()` ✅ |
| `src/data/fred_data.py` | Agent ETL | FRED vintages → PostgreSQL | `test_fred_vintage_respected()` ✅ |
| `scripts/bootstrap_market_data.py` | Agent ETL | ~2100 jours QQQ en DB | `SELECT COUNT(*) FROM market_data` ≈ 2100 |
| `scripts/bootstrap_fred.py` | Agent ETL | 5 indicateurs 2018-2026 | Valeurs présentes pour chaque indicateur |

**Critère de passage semaine 2 :**
- `make up` → 6 services healthy
- `SELECT COUNT(*) FROM market_data WHERE ticker='QQQ'` → ~2100 lignes, zéro NaN

---

## Semaine 2 — News + NLP + Features techniques

**Objectif : sentiment_daily et features techniques peuplés**

| Tâche | Agent | Livrable | Critère de validation |
|---|---|---|---|
| `scripts/bootstrap_gdelt.py` | Agent ETL | ~500k articles 2018-2025 | `SELECT COUNT(*) FROM news_raw` > 100k |
| `src/data/rss_fetcher.py` | Agent ETL | Flux RSS production | `test_rss_timestamp_filter()` ✅ |
| `src/nlp/sentiment.py` | Agent NLP | FinBERT local opérationnel | `test_score_range()` ✅ |
| `src/nlp/aggregation.py` | Agent NLP | sentiment_daily peuplé 2018-2026 | ~2000 lignes en DB |
| `src/features/technical.py` | Agent Features | RSI/MACD/ATR/etc. | `test_technical_ranges()` ✅ |
| `src/features/macro.py` | Agent Features | Features FRED par date | `test_macro_vintage_respected()` ✅ |

**Parallélisable dès semaine 1 validée :**
Agent NLP et Agent Features peuvent travailler simultanément.

**Critère de passage semaine 3 :**
- `SELECT COUNT(*) FROM sentiment_daily` → ~2000 lignes
- RSI calculé sans NaN sur 2018-2026
- FinBERT répond en < 2s par batch de 32 articles

---

## Semaine 3 — Feature matrix + Modélisation ML

**Objectif : XGBoost entraîné sur 5 folds, MLflow peuplé**

| Tâche | Agent | Livrable | Critère de validation |
|---|---|---|---|
| `src/features/fusion.py` | Agent Features | features_daily peuplé | `test_no_nan_in_matrix()` ✅ |
| `src/models/train.py` | Agent ML | Walk-forward 5 folds XGBoost + LSTM | `test_no_data_leakage()` ✅ |
| `src/models/evaluate.py` | Agent ML | Métriques + ablation NLP on/off | F1-macro Fold 5 loggué dans MLflow |
| `src/models/predict.py` | Agent ML | Interface `predict()` complète | `test_predict_output_schema()` ✅ |
| `tests/test_integration.py` (partiel) | Tech Lead | ETL → Features → Labels | Pipeline sans erreur sur 2022 |

**Critère de passage semaine 4 :**
- MLflow affiche 5 runs avec `recall_crush`, `f1_macro`, `sharpe` loggués
- `predict('QQQ', date.today())` retourne un dict valide

---

## Semaine 4 — Backtest + SHAP + Backend API

**Objectif : backtest documenté, API REST fonctionnelle**

| Tâche | Agent | Livrable | Critère de validation |
|---|---|---|---|
| `src/models/backtest.py` | Agent Backtest | 4 stratégies comparées sur Fold 5 | `test_transaction_costs_applied()` ✅ |
| `notebooks/05_backtest.ipynb` | Agent Backtest | Graphiques performance exportés | Sharpe SentixPredict calculé et visible |
| `src/models/explainer.py` | Agent SHAP | SHAP top-5 par prédiction | `test_shap_sum_equals_prediction()` ✅ |
| `backend/app/` complet | Agent API | 5 endpoints + schemas Pydantic | `test_health_returns_200()` ✅ |
| `backend/Dockerfile` | Agent API | Image Docker fonctionnelle | `docker compose up backend` healthy |

**Critère de passage semaine 5 :**
- `curl http://localhost:8000/api/predict?ticker=QQQ` → JSON valide avec signal + SHAP
- `curl http://localhost:8000/api/backtest/summary?ticker=QQQ` → 4 stratégies comparées
- Cache DB fonctionnel : 2ème appel identique → 0 appel ML

---

## Semaine 5 — Frontend React + Tests E2E + Polish final

**Objectif : démo complète end-to-end, reproductible en `make up && make bootstrap`**

| Tâche | Agent | Livrable | Critère de validation |
|---|---|---|---|
| `frontend/src/` complet | Agent Frontend | Dashboard 3 zones opérationnel | `test_dashboard_loads()` ✅ |
| `frontend/Dockerfile` | Agent Frontend | Image Docker fonctionnelle | `docker compose up frontend` healthy |
| `dags/sentixpredict_daily.py` | Agent DevOps | DAG Airflow quotidien | DAG visible + triggerable dans UI Airflow |
| `tests/test_integration.py` complet | Tech Lead | Pipeline E2E complet | 100% tests verts |
| `tests/test_frontend.py` | Agent Frontend | Tests E2E via playwright | Signal affiché correctement |
| `notebooks/06_shap_analysis.ipynb` | Agent SHAP | Analyse globale + 3 événements réels | Beeswarm + waterfall exportés |
| README final polish | Tech Lead | Screenshots + quick start | Reproduit par un tiers en < 15 min |

---

## Critère de livraison finale — checklist

```
□ make build              → 6 services healthy (postgres, mlflow, airflow,
                            backend, frontend, nginx)
□ make bootstrap          → données 2018-2026 en DB (market + macro + news)
□ curl /api/health        → {"status": "ok", "model_version": "xgb_fold5_v1"}
□ curl /api/signal/latest → Signal QQQ avec SHAP JSON valide
□ http://localhost         → Dashboard React s'affiche (signal + probabilités + SHAP)
□ http://localhost/history → Historique 30 jours visible
□ http://localhost/backtest→ Tableau 4 stratégies + graphique performance
□ http://localhost:5000    → MLflow : 5 folds loggués avec toutes les métriques
□ http://localhost:8080    → Airflow : DAG sentixpredict_daily actif
□ pytest tests/ -v        → 100% des tests passent
□ make clean && make build → Reproductible depuis zéro
```

---

## Template de prompt Tech Lead → Agent

Utilise exactement ce template pour chaque session de travail avec un agent :

```
=== CONTEXTE PROJET (obligatoire) ===
[Coller le contenu complet de ARCHITECTURE.md]

=== CONTEXTE MODULE (obligatoire) ===
[Coller le contenu complet de AGENT_CONTEXT_[MODULE].md]

=== SEMAINE EN COURS ===
Semaine [N] — [Objectif de la semaine]

=== TA TÂCHE AUJOURD'HUI ===
Implémente [fichier.py ou fichier.tsx] avec les fonctions/composants suivants :
- [fonction_1 ou composant_1] : [description précise]
- [fonction_2 ou composant_2] : [description précise]

Contraintes :
- N'utilise que les dépendances listées dans ton AGENT_CONTEXT
- Respecte exactement les signatures d'interface définies dans ARCHITECTURE.md
- Ajoute les tests correspondants
- Chaque fonction/composant public doit avoir une docstring ou JSDoc
- Utilise src/utils/logger.py pour le logging Python (pas de print())
- TypeScript strict : zéro any

Livrable attendu :
- Le fichier complet, prêt à être commité
- Les tests dans tests/test_[module].py ou test_frontend.py
- Un commentaire sur les décisions techniques non triviales

⚠️  Ne modifie pas les interfaces publiques sans me le signaler explicitement.
=== FIN DU PROMPT ===
```

---

*SPRINT.md — SentixPredict MVP v2 — Juin 2026*
