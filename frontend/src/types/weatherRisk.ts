export interface RiskFactorDetail {
  name: string;
  score: number;
  level: 'Low' | 'Medium' | 'High' | string;
  rationale: string;
}

export interface DailyForecastItem {
  date: string;
  temp_max_c: number | null;
  temp_min_c: number | null;
  rainfall_mm: number | null;
  rain_probability_pct: number | null;
  wind_speed_max_kmh?: number | null;
}

export interface RiskPredictionResult {
  id: string;
  farm_id: string;
  farm_name: string;
  overall_risk_level: 'Low' | 'Medium' | 'High' | string;
  overall_risk_score: number;
  drought_risk: RiskFactorDetail;
  waterlogging_risk: RiskFactorDetail;
  heat_stress_risk: RiskFactorDetail;
  wind_damage_risk: RiskFactorDetail;
  fungal_condition_risk: RiskFactorDetail;
  recommendations: string[];
  methodology_type: string;
  methodology_notice: string;
  weather_snapshot: {
    temperature_c?: number;
    humidity_pct?: number;
    rainfall_mm?: number;
    wind_speed_kmh?: number;
    rain_probability_pct?: number | null;
    recorded_at?: string;
    daily_forecast?: DailyForecastItem[];
  };
  created_at: string;
}

export interface FarmWeatherForecast {
  farm_id: string;
  farm_name: string;
  location: string;
  latitude: number | null;
  longitude: number | null;
  temperature_c: number;
  humidity_pct: number;
  rainfall_mm: number;
  wind_speed_kmh: number;
  rain_probability_pct: number | null;
  source: string;
  recorded_at: string;
  daily_forecast: DailyForecastItem[];
}
