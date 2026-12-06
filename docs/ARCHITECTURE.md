# SAIS — System Architecture

## 1. Architectural Philosophy

**SMART AGRICULTURE INTELLIGENCE SYSTEM (SAIS)** follows a **modular monolith backend + decoupled SPA frontend** architecture paired with **offline reproducible ML/DL training pipelines**:

- **Separation of Concerns:** API routing, authentication, database persistence, external API clients, ML/DL inference, and cross-module insight synthesis live in dedicated Python packages.
- **Strict Ownership Isolation:** Every farm-scoped resource (`Farms`, `SoilInformation`, `CropHistory`, `WeatherHistory`, `CropRecommendations`, `RiskPredictions`, `HarvestPredictions`, `DiseasePredictions`) is tied directly or transitively to `users.id`, enforced at the service/query layer.
- **Honest AI & Data Transparency:**
  - Models are trained offline in `ml_pipelines/` and `dl_pipelines/`, evaluated on held-out splits, and saved alongside authentic `metrics.json` reports in `trained_models/`.
  - Where external data or labelled training sets are unavailable (e.g., region-specific weather-risk labels or Agmarknet API keys), the system clearly distinguishes rule-based prototypes or user-uploaded CSV data rather than fabricating metrics or prices.

---

## 2. High-Level Component Diagram

```mermaid
flowchart TB
    subgraph Client["Frontend SPA (React + TypeScript + Tailwind + Framer Motion)"]
        LP["Landing Page & Design System"]
        AUTH_UI["Auth Pages (Login / Register / Reset)"]
        DASH["Dashboard & AI Insights"]
        MODS["6 Intelligence Modules UI"]
    end

    subgraph API["FastAPI Backend (backend/app)"]
        GW["API v1 Routers (/api/v1/*)"]
        SEC["Auth & JWT Guard (Argon2 + HS256)"]
        SVC["Domain Services & AI Insights Engine"]
        ML_INF["ML Inference & SHAP Service"]
        DL_INF["PyTorch CV Inference & KB"]
        EXT["External Integrations"]
    end

    subgraph Data["Persistence & Artifacts"]
        PG[("PostgreSQL 16 (11 Tables)")]
        MODELS["trained_models/ (.joblib, .pt, metrics.json)"]
    end

    subgraph External["External Services"]
        METEO["Open-Meteo Weather & Geocoding API"]
        AGMARK["Agmarknet / data.gov.in API (+ CSV Fallback)"]
    end

    Client -->|HTTPS REST + Bearer JWT| GW
    GW --> SEC --> SVC
    SVC --> PG
    SVC --> ML_INF --> MODELS
    SVC --> DL_INF --> MODELS
    SVC --> EXT
    EXT --> METEO
    EXT --> AGMARK
```

---

## 3. Frontend Architecture (`frontend/src/`)

- **Design System ("Obsidian Canopy"):**
  - Palette: Deep forest green (`#06281E`), Emerald (`#10B981`), Lime accent (`#84CC16`), Charcoal/dark-forest canvas (`#050B09`), Dark glassmorphism cards (`rgba(11, 24, 19, 0.72)` with subtle emerald-tinted borders).
  - Typography: `Plus Jakarta Sans` (display/headings) + `Inter` (UI/body) + `JetBrains Mono` (metrics/data).
  - Motion: Framer Motion `AnimatePresence` route transitions, staggered KPI cards, animated counters, and smooth skeleton loaders.
- **State & Networking:**
  - `AuthContext` manages JWT access token lifecycle, user profile hydration, and automatic route protection (`ProtectedRoute`).
  - `services/api.ts` centralizes HTTP interceptors, bearer token attachment, and uniform error normalization.

---

## 4. Backend & Security Architecture (`backend/app/`)

1. **Configuration (`core/config.py`):** Pydantic `BaseSettings` reading solely from environment variables / `.env`. No hardcoded credentials.
2. **Authentication (`auth/`):**
   - Passwords hashed with `Argon2` (via `pwdlib` / `passlib[argon2]`).
   - Short-lived JWT Access Tokens + Refresh Tokens.
   - Password reset tokens stored hashed/timed; SMTP integration optional and documented for production.
3. **Database Layer (`db/` & `models/`):**
   - SQLAlchemy 2.0 declarative models managed via Alembic migrations.
   - Reusable repository/service helpers enforce `user_id == current_user.id` on all read/write/delete operations.
4. **AI Insights Engine (`services/insights_service.py`):**
   - Aggregates only **persisted, real results** from the user's farms:
     - Latest soil & crop recommendation
     - Current farm weather & risk flags
     - Tracked commodity market price movements
     - Latest harvest window estimate
     - Recent leaf disease detections
   - Emits transparent empty-state guidance when a module hasn't been run yet.

---

## 5. ML & Deep Learning Pipeline Architecture

| Module | Offline Pipeline | Inference Runtime | Explainability & Guardrails |
| :--- | :--- | :--- | :--- |
| **Crop Recommendation** | `ml_pipelines/crop_recommendation/` (Decision Tree, Random Forest, XGBoost) | `backend/app/ml/crop_recommender.py` | Top-k probabilities, SHAP feature contributions, dataset bounds check |
| **Weather & Risk Analysis** | `ml_pipelines/weather_risk/` (ML + transparent domain rules if labelled disaster data is absent) | `backend/app/ml/risk_analyzer.py` | Explicit separation of ML-derived vs. rule-based indicators; never claims weather proves disease |
| **Market Intelligence** | `ml_pipelines/market_forecasting/` (Time-series when history suffices) | `backend/app/services/market_service.py` | Historical vs. forecasted values visually & structurally separated |
| **Harvest Prediction** | `ml_pipelines/harvest_prediction/` (Linear, Random Forest, XGBoost Regressors) | `backend/app/ml/harvest_predictor.py` | MAE/RMSE/R² reported honestly; prediction uncertainty intervals shown |
| **Leaf Disease Detection** | `dl_pipelines/leaf_disease/` (PyTorch transfer learning: MobileNetV3 / EfficientNet-B0 / ResNet) | `backend/app/dl/disease_classifier.py` | OpenCV/Pillow preprocessing, low-confidence warning (< threshold), non-prescriptive management KB |

---

## 6. Phased Delivery Plan

1. **Phase 1:** Project architecture and folder structure *(Current)*
2. **Phase 2:** Frontend design system and animated landing page
3. **Phase 3:** Login, registration and authentication
4. **Phase 4:** Backend and PostgreSQL database
5. **Phase 5:** Main dashboard and Farmer Profile
6. **Phase 6:** Crop Recommendation ML model
7. **Phase 7:** Weather and Agricultural Risk Analysis
8. **Phase 8:** Market Intelligence
9. **Phase 9:** Harvest Prediction
10. **Phase 10:** AI Leaf Disease Detection
11. **Phase 11:** Integration of all modules & central AI Insights
12. **Phase 12:** Testing, debugging and deployment
