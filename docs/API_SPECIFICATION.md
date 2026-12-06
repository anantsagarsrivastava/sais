# SAIS — REST API Specification (`/api/v1`)

All protected endpoints require `Authorization: Bearer <access_token>`. Farm-scoped endpoints enforce ownership (`resource.user_id == current_user.id`).

---

## 1. Health & System
- `GET /api/v1/health` — Backend health, DB connectivity, and loaded ML/DL model status.

## 2. Authentication & Profile (`/auth`, `/users`)
- `POST /api/v1/auth/register` — Register new farmer account (Full Name, Email, Password, Phone, Location).
- `POST /api/v1/auth/login` — Authenticate and issue JWT access + refresh tokens.
- `POST /api/v1/auth/refresh` — Rotate/refresh access token.
- `POST /api/v1/auth/logout` — Client token invalidation / session cleanup.
- `POST /api/v1/auth/forgot-password` — Initiate password reset flow.
- `POST /api/v1/auth/reset-password` — Complete password reset with valid token.
- `GET /api/v1/users/me` — Get current user & farmer profile.
- `PUT /api/v1/users/me` — Update current user & farmer profile.

## 3. Farmer & Farm Management (`/farms`)
- `GET /api/v1/farms` — List authenticated user's farms.
- `POST /api/v1/farms` — Create farm + initial soil record (geocodes location for weather).
- `GET /api/v1/farms/{farm_id}` — Get detailed farm profile + soil + crop history.
- `PUT /api/v1/farms/{farm_id}` — Update farm metadata.
- `DELETE /api/v1/farms/{farm_id}` — Delete farm (owner only).
- `PUT /api/v1/farms/{farm_id}/soil` — Update soil NPK, pH, and organic carbon.
- `POST /api/v1/farms/{farm_id}/crop-history` — Add past crop record.

## 4. Dashboard & AI Insights (`/dashboard`)
- `GET /api/v1/dashboard/summary` — Aggregated KPIs (total area, current crop, weather, risk, next harvest) computed from real user records.
- `GET /api/v1/dashboard/insights` — Cross-module AI Agricultural Insights generated strictly from available module outputs.
- `GET /api/v1/predictions/history` — Unified, filterable prediction history across Crop, Risk, Harvest, and Disease modules.

## 5. AI Crop Recommendation (`/crop-recommendation`)
- `POST /api/v1/crop-recommendation/predict` — Predict best crop + alternatives + probabilities + SHAP explanation (via `farm_id` or manual NPK/climate inputs).
- `GET /api/v1/crop-recommendation/model-info` — Real evaluation metrics (accuracy, precision, recall, F1, confusion matrix, dataset limitations).
- `GET /api/v1/crop-recommendation/history` — User's past crop recommendations.

## 6. Weather & Agricultural Risk Analysis (`/weather-risk`)
- `GET /api/v1/weather-risk/farm/{farm_id}` — Fetch live Open-Meteo current + 7-day forecast and store/refresh `weather_history`.
- `POST /api/v1/weather-risk/analyze` — Compute 5 risk dimensions (Drought, Waterlogging, Heat Stress, Wind Damage, Fungal-Favourable Conditions), risk levels, explanations, and precautions.
- `GET /api/v1/weather-risk/history/{farm_id}` — Historical risk assessments.

## 7. Crop Market Intelligence (`/market`)
- `GET /api/v1/market/filters` — Available crops, states, districts, markets in persisted records.
- `GET /api/v1/market/prices` — Historical min/max/modal prices filtered by crop, state, district, market, date range.
- `GET /api/v1/market/compare` — Multi-market price comparison for a selected crop.
- `GET /api/v1/market/forecast` — Time-series forecast (clearly flagged as forecast vs. historical, returned only when sufficient history exists).
- `POST /api/v1/market/upload-csv` — Upload authentic market CSV data when Agmarknet API key is unavailable.

## 8. Harvest Prediction (`/harvest`)
- `POST /api/v1/harvest/predict` — Predict harvest date, duration, yield (where supported by trained dataset), uncertainty range, and key drivers.
- `GET /api/v1/harvest/model-info` — Real regression metrics (MAE, RMSE, R²) & dataset notes.
- `GET /api/v1/harvest/history` — User's harvest predictions.

## 9. AI Leaf Disease Detection (`/leaf-disease`)
- `POST /api/v1/leaf-disease/predict` — Multipart image upload, OpenCV/Pillow validation & preprocessing, PyTorch classification, confidence + low-confidence warning + knowledge base advisory.
- `GET /api/v1/leaf-disease/knowledge-base` — Browse supported plant classes & disease advisory entries.
- `GET /api/v1/leaf-disease/history` — User's leaf scan history.
