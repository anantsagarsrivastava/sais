export interface SoilInformation {
  id: string;
  farm_id: string;
  soil_ph: number | null;
  nitrogen: number | null;
  phosphorus: number | null;
  potassium: number | null;
  organic_carbon: number | null;
  recorded_at: string;
}

export interface CropHistoryItem {
  id: string;
  farm_id: string;
  crop_name: string;
  season: string | null;
  sowing_date: string | null;
  harvest_date: string | null;
  actual_yield_kg_per_ha: number | null;
  notes: string | null;
  created_at: string;
}

export interface DailyForecastPoint {
  date: string;
  temp_max_c: number | null;
  temp_min_c: number | null;
  rainfall_mm: number | null;
  rain_probability_pct: number | null;
}

export interface WeatherSnapshot {
  id: string;
  farm_id: string;
  recorded_at: string;
  temperature_c: number;
  humidity_pct: number;
  rainfall_mm: number;
  wind_speed_kmh: number;
  rain_probability_pct: number | null;
  source: string;
  daily_forecast: DailyForecastPoint[];
}

export interface Farm {
  id: string;
  user_id: string;
  farm_name: string;
  location: string;
  state: string;
  district: string;
  latitude: number | null;
  longitude: number | null;
  farm_area_hectares: number;
  soil_type: string | null;
  irrigation_availability: string | null;
  current_crop: string | null;
  previous_crop: string | null;
  sowing_date: string | null;
  growing_season: string | null;
  soil_info: SoilInformation | null;
  crop_history: CropHistoryItem[];
  latest_weather: WeatherSnapshot | null;
  created_at: string;
  updated_at: string;
}

export interface FarmCreatePayload {
  farm_name: string;
  location: string;
  state: string;
  district: string;
  farm_area_hectares: number;
  soil_type?: string | null;
  irrigation_availability?: string | null;
  current_crop?: string | null;
  previous_crop?: string | null;
  sowing_date?: string | null;
  growing_season?: string | null;
  soil_ph?: number | null;
  nitrogen?: number | null;
  phosphorus?: number | null;
  potassium?: number | null;
  organic_carbon?: number | null;
  auto_fetch_weather?: boolean;
}

export interface SoilUpdatePayload {
  soil_ph?: number | null;
  nitrogen?: number | null;
  phosphorus?: number | null;
  potassium?: number | null;
  organic_carbon?: number | null;
}

export interface CropHistoryCreatePayload {
  crop_name: string;
  season?: string | null;
  sowing_date?: string | null;
  harvest_date?: string | null;
  actual_yield_kg_per_ha?: number | null;
  notes?: string | null;
}

export interface InsightItem {
  category: string;
  severity: 'info' | 'warning' | 'critical' | 'positive' | string;
  title: string;
  message: string;
  source_module: string;
}

export interface DashboardSummary {
  farmer_name: string;
  total_farms: number;
  total_farm_area_hectares: number;
  primary_location: string | null;
  current_crop: string | null;
  weather_risk_level: string | null;
  next_expected_harvest_date: string | null;
  next_expected_harvest_crop: string | null;
  current_weather: {
    temperature_c: number;
    humidity_pct: number;
    rainfall_mm: number;
    wind_speed_kmh: number;
    recorded_at: string;
    source: string;
  } | null;
  weather_trends: Array<{
    date: string;
    temp_max_c: number | null;
    temp_min_c: number | null;
    rainfall_mm: number;
  }>;
  crop_performance: Array<{
    label: string;
    yield_kg_per_ha: number;
  }>;
  market_price_trends: Array<{
    date: string;
    crop: string;
    modal_price: number;
    min_price: number | null;
    max_price: number | null;
  }>;
  historical_predictions: Array<{
    module: string;
    count: number;
  }>;
}

export interface PredictionHistoryItem {
  id: string;
  module: string;
  farm_id: string | null;
  title: string;
  summary: string;
  confidence_or_score: number | null;
  created_at: string;
}
