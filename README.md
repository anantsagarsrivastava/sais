# SMART AGRICULTURE INTELLIGENCE SYSTEM (SAIS)

An AI-powered agricultural decision-support platform designed to help farmers make data-driven decisions using machine learning, deep learning, real-time weather intelligence, market analysis, and computer vision.

> **Status:** All 12 Phases Complete — Production-Ready Local & Cloud Deployment Configured

---

## Core Capabilities

1. **Farmer & Farm Profile Management** — Multi-farm management, soil NPK/pH tracking, crop history, and location-linked weather syncing.
2. **AI Crop Recommendation** — Supervised ML classification (`Decision Tree`, `Random Forest`, `XGBoost`) with SHAP feature explanations and probability breakdowns.
3. **Weather & Agricultural Risk Analysis** — Live Open-Meteo integration and risk assessment for Drought, Waterlogging, Heat Stress, Wind Damage, and Fungal-Favourable Conditions.
4. **Crop Market Intelligence** — Historical commodity prices (Agmarknet / `data.gov.in` + CSV upload), market comparisons, and clearly labeled time-series forecasts.
5. **Harvest Prediction** — Regression-based (`Linear Regression`, `Random Forest`, `XGBoost`) harvest window, crop duration, and yield/uncertainty estimation.
6. **AI Leaf Disease Detection** — PyTorch transfer-learning vision pipeline (`MobileNet` / `EfficientNet` / `ResNet`) with confidence thresholds, low-confidence warnings, and a curated disease knowledge base.
7. **Central AI Insights Engine** — Synthesizes real outputs across all modules into actionable farm-level insights without fabricating missing data.

---

## Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React, TypeScript, Tailwind CSS, Framer Motion, Lucide React, Recharts |
| **Backend** | Python 3.13+, FastAPI, Pydantic v2, Uvicorn |
| **Database** | PostgreSQL 16, SQLAlchemy 2.0 ORM, Alembic Migrations |
| **Authentication** | Argon2 / bcrypt password hashing, JWT (Access & Refresh), User-scoped RBAC |
| **Machine Learning** | Scikit-learn, XGBoost, Pandas, NumPy, SHAP |
| **Deep Learning & CV** | PyTorch, Torchvision (`EfficientNet` / `MobileNet` / `ResNet`), OpenCV, Pillow |
| **External APIs** | Open-Meteo (Weather & Geocoding), Agmarknet / `data.gov.in` (Market Data) |

---

## Project Structure

```text
sais/
├── frontend/                   # React + TypeScript + Tailwind + Framer Motion SPA
│   ├── public/                 # Static assets & photography
│   ├── src/
│   │   ├── components/         # Reusable UI, layout, charts, landing, module widgets
│   │   ├── context/            # Auth & global theme/farm state providers
│   │   ├── hooks/              # Custom React hooks
│   │   ├── pages/              # Public landing, Auth pages, Dashboard & 6 module views
│   │   ├── services/           # Typed Axios/Fetch API clients
│   │   ├── types/              # TypeScript interfaces mirroring backend schemas
│   │   └── utils/              # Formatters, validators, chart helpers
│   └── tests/                  # Frontend unit & component tests
├── backend/                    # FastAPI application
│   ├── alembic/                # Database migrations
│   ├── app/
│   │   ├── api/v1/             # Modular REST routers
│   │   ├── auth/               # JWT, password hashing, dependency guards
│   │   ├── core/               # Settings, logging, exception handlers
│   │   ├── db/                 # SQLAlchemy engine, session, base models
│   │   ├── dl/                 # PyTorch inference wrapper & disease knowledge base
│   │   ├── integrations/       # Open-Meteo & Agmarknet HTTP clients
│   │   ├── ml/                 # Sklearn/XGBoost model loaders & SHAP explainers
│   │   ├── models/             # SQLAlchemy ORM models (11 core tables)
│   │   ├── schemas/            # Pydantic request/response schemas
│   │   ├── services/           # Business logic & AI Insights aggregator
│   │   └── utils/              # Image validation, geospatial helpers
│   └── tests/                  # Pytest unit & integration tests
├── ml_pipelines/               # Offline EDA, training & evaluation scripts
│   ├── crop_recommendation/
│   ├── weather_risk/
│   ├── harvest_prediction/
│   └── market_forecasting/
├── dl_pipelines/               # Offline PyTorch training & evaluation scripts
│   └── leaf_disease/
├── datasets/                   # Raw & processed datasets (gitignored large binaries)
├── trained_models/             # Serialized models & authentic evaluation reports
├── docs/                       # Architecture, DB schema, API specs, progress report
├── .env.example                # Environment variable template
├── .gitignore
└── docker-compose.yml          # PostgreSQL + Backend + Frontend services
```

---

## Documentation Index

- [System Architecture](docs/ARCHITECTURE.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [API Specification](docs/API_SPECIFICATION.md)
- [Project Progress Report](docs/PROGRESS_REPORT.md)
- [Beginner Cloud Deployment Guide (Free Hosting)](docs/DEPLOYMENT.md)

---

## Quick Setup & Deployment

1. Copy `.env.example` to `.env` and set strong secrets, PostgreSQL credentials, and optional `DATA_GOV_IN_API_KEY`.
2. Start PostgreSQL (local install or `docker compose up -d postgres`).
3. Run backend migrations (`alembic -c backend/alembic.ini upgrade head`) and start FastAPI (`uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000`).
4. Install frontend dependencies (`npm install` inside `frontend/`) and run Vite (`npm run dev` or `npm run build`).
5. **Free Cloud Deployment (Vercel + Modal + Neon):** Follow the step-by-step instructions in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) using [deploy/modal_app.py](deploy/modal_app.py).
6. **Full Docker Compose:** Run `docker compose up --build` from the repository root.
