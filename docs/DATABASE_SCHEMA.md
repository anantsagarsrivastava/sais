# SAIS — Database Schema Specification (PostgreSQL)

All 11 core tables use PostgreSQL 16 with SQLAlchemy 2.0 ORM and Alembic migrations. Timestamps use `TIMESTAMPTZ` (`UTC`). User isolation is enforced via `user_id` ownership chains.

---

## Entity Relationship Overview

```mermaid
erDiagram
    users ||--o| farmer_profiles : has
    users ||--o{ farms : owns
    farms ||--o| soil_information : measures
    farms ||--o{ crop_history : logs
    farms ||--o{ weather_history : caches
    farms ||--o{ crop_recommendations : receives
    farms ||--o{ risk_predictions : assesses
    farms ||--o{ harvest_predictions : estimates
    farms ||--o{ disease_predictions : scans
    users ||--o{ crop_recommendations : requests
    users ||--o{ risk_predictions : requests
    users ||--o{ harvest_predictions : requests
    users ||--o{ disease_predictions : uploads
```

---

## Table Definitions

### 1. `users`
- `id` (UUID / BigInt PK)
- `full_name` (VARCHAR(120), NOT NULL)
- `email` (VARCHAR(255), UNIQUE, INDEXED, NOT NULL)
- `password_hash` (VARCHAR(255), NOT NULL — Argon2/bcrypt)
- `phone_number` (VARCHAR(30))
- `location` (VARCHAR(200))
- `is_active` (BOOLEAN, DEFAULT TRUE)
- `reset_token_hash` (VARCHAR(255), NULLABLE)
- `reset_token_expires_at` (TIMESTAMPTZ, NULLABLE)
- `created_at`, `updated_at` (TIMESTAMPTZ)

### 2. `farmer_profiles`
- `id` (PK)
- `user_id` (FK -> `users.id` ON DELETE CASCADE, UNIQUE)
- `primary_state` (VARCHAR(100))
- `primary_district` (VARCHAR(100))
- `preferred_units` (VARCHAR(20), DEFAULT `'metric'`)
- `experience_years` (INTEGER, NULLABLE)
- `bio` (TEXT, NULLABLE)
- `created_at`, `updated_at` (TIMESTAMPTZ)

### 3. `farms`
- `id` (PK)
- `user_id` (FK -> `users.id` ON DELETE CASCADE, INDEXED)
- `farm_name` (VARCHAR(150), NOT NULL)
- `location` (VARCHAR(200), NOT NULL)
- `state` (VARCHAR(100), NOT NULL)
- `district` (VARCHAR(100), NOT NULL)
- `latitude` (DOUBLE PRECISION, NULLABLE — geocoded for Open-Meteo)
- `longitude` (DOUBLE PRECISION, NULLABLE)
- `farm_area_hectares` (NUMERIC(10, 2), NOT NULL)
- `soil_type` (VARCHAR(80))
- `irrigation_availability` (VARCHAR(60))
- `current_crop` (VARCHAR(100))
- `previous_crop` (VARCHAR(100))
- `sowing_date` (DATE, NULLABLE)
- `growing_season` (VARCHAR(50))
- `created_at`, `updated_at` (TIMESTAMPTZ)

### 4. `soil_information`
- `id` (PK)
- `farm_id` (FK -> `farms.id` ON DELETE CASCADE, UNIQUE/latest)
- `soil_ph` (NUMERIC(4, 2))
- `nitrogen` (NUMERIC(8, 2))
- `phosphorus` (NUMERIC(8, 2))
- `potassium` (NUMERIC(8, 2))
- `organic_carbon` (NUMERIC(6, 2), NULLABLE)
- `recorded_at` (TIMESTAMPTZ)

### 5. `crop_history`
- `id` (PK)
- `farm_id` (FK -> `farms.id` ON DELETE CASCADE, INDEXED)
- `crop_name` (VARCHAR(100), NOT NULL)
- `season` (VARCHAR(50))
- `sowing_date` (DATE)
- `harvest_date` (DATE, NULLABLE)
- `actual_yield_kg_per_ha` (NUMERIC(10, 2), NULLABLE)
- `notes` (TEXT)
- `created_at` (TIMESTAMPTZ)

### 6. `weather_history`
- `id` (PK)
- `farm_id` (FK -> `farms.id` ON DELETE CASCADE, INDEXED)
- `recorded_at` (TIMESTAMPTZ, INDEXED)
- `temperature_c` (NUMERIC(5, 2))
- `humidity_pct` (NUMERIC(5, 2))
- `rainfall_mm` (NUMERIC(7, 2))
- `wind_speed_kmh` (NUMERIC(6, 2))
- `rain_probability_pct` (NUMERIC(5, 2), NULLABLE)
- `source` (VARCHAR(50), DEFAULT `'open-meteo'`)
- `raw_payload` (JSONB)

### 7. `crop_recommendations`
- `id` (PK)
- `user_id` (FK -> `users.id` ON DELETE CASCADE, INDEXED)
- `farm_id` (FK -> `farms.id` ON DELETE SET NULL, NULLABLE)
- `input_features` (JSONB — N, P, K, temp, humidity, pH, rainfall)
- `recommended_crop` (VARCHAR(100), NOT NULL)
- `confidence` (NUMERIC(5, 4))
- `alternatives` (JSONB — top-k alternatives & probabilities)
- `shap_explanation` (JSONB — feature contributions)
- `model_version` (VARCHAR(80))
- `created_at` (TIMESTAMPTZ)

### 8. `risk_predictions`
- `id` (PK)
- `user_id` (FK -> `users.id` ON DELETE CASCADE, INDEXED)
- `farm_id` (FK -> `farms.id` ON DELETE CASCADE, INDEXED)
- `overall_risk_level` (VARCHAR(20) — `Low` | `Medium` | `High`)
- `overall_risk_score` (NUMERIC(5, 2))
- `drought_risk` (JSONB — score, level, rationale)
- `waterlogging_risk` (JSONB)
- `heat_stress_risk` (JSONB)
- `wind_damage_risk` (JSONB)
- `fungal_condition_risk` (JSONB)
- `recommendations` (JSONB)
- `methodology_type` (VARCHAR(50) — e.g., `rule_based_prototype` or `hybrid_ml`)
- `created_at` (TIMESTAMPTZ)

### 9. `market_prices`
- `id` (PK)
- `crop_name` (VARCHAR(100), INDEXED, NOT NULL)
- `state` (VARCHAR(100), INDEXED, NOT NULL)
- `district` (VARCHAR(100), INDEXED)
- `market_name` (VARCHAR(150), INDEXED)
- `price_date` (DATE, INDEXED, NOT NULL)
- `min_price` (NUMERIC(10, 2))
- `max_price` (NUMERIC(10, 2))
- `modal_price` (NUMERIC(10, 2), NOT NULL)
- `unit` (VARCHAR(30), DEFAULT `'INR/Quintal'`)
- `data_source` (VARCHAR(80) — `agmarknet_api` | `csv_upload`)
- `uploaded_by_user_id` (FK -> `users.id` ON DELETE SET NULL, NULLABLE)
- `created_at` (TIMESTAMPTZ)

### 10. `harvest_predictions`
- `id` (PK)
- `user_id` (FK -> `users.id` ON DELETE CASCADE, INDEXED)
- `farm_id` (FK -> `farms.id` ON DELETE SET NULL, NULLABLE)
- `crop_name` (VARCHAR(100), NOT NULL)
- `sowing_date` (DATE, NOT NULL)
- `estimated_harvest_date` (DATE, NOT NULL)
- `expected_duration_days` (INTEGER, NOT NULL)
- `predicted_yield` (NUMERIC(10, 2), NULLABLE)
- `uncertainty_range` (JSONB, NULLABLE)
- `influencing_factors` (JSONB)
- `model_version` (VARCHAR(80))
- `created_at` (TIMESTAMPTZ)

### 11. `disease_predictions`
- `id` (PK)
- `user_id` (FK -> `users.id` ON DELETE CASCADE, INDEXED)
- `farm_id` (FK -> `farms.id` ON DELETE SET NULL, NULLABLE)
- `image_path` (VARCHAR(500), NOT NULL)
- `predicted_label` (VARCHAR(150), NOT NULL)
- `confidence` (NUMERIC(5, 4), NOT NULL)
- `low_confidence_warning` (BOOLEAN, NOT NULL)
- `top_predictions` (JSONB)
- `advisory_snapshot` (JSONB — symptoms, causes, prevention, management)
- `model_version` (VARCHAR(80))
- `created_at` (TIMESTAMPTZ)
