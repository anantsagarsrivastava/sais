export interface HarvestPredictPayload {
  farm_id?: string | null;
  crop_type?: string | null;
  sowing_date?: string | null;
  country_area?: string;
  avg_temp_c?: number | null;
  annual_rainfall_mm?: number | null;
  irrigation_availability?: string | null;
  soil_ph?: number | null;
}

export interface InfluencingFactor {
  factor: string;
  detail: string;
}

export interface HarvestPredictionResult {
  id: string;
  farm_id: string | null;
  crop_name: string;
  sowing_date: string;
  estimated_harvest_date: string;
  expected_duration_days: number;
  predicted_yield: number | null;
  uncertainty_range: {
    yield_unit?: string;
    yield_low?: number | null;
    yield_high?: number | null;
    rmse_margin?: number | null;
    harvest_earliest?: string;
    harvest_latest?: string;
  } | null;
  influencing_factors: InfluencingFactor[];
  yield_note: string;
  model_name: string;
  model_version: string;
  created_at: string;
}

export interface HarvestModelComparisonRow {
  model_name: string;
  mae_kg_per_ha: number;
  rmse_kg_per_ha: number;
  r2_score: number;
}

export interface HarvestModelInfo {
  generated_at: string;
  dataset: {
    file: string;
    total_rows: number;
    train_rows: number;
    test_rows: number;
    num_countries: number;
    crops: string[];
    year_range: [number, number];
    target_unit: string;
  };
  model_comparisons: HarvestModelComparisonRow[];
  selected_model: {
    model_name: string;
    model_version: string;
    mae_kg_per_ha: number;
    rmse_kg_per_ha: number;
    r2_score: number;
  };
  dataset_limitations: string[];
}
