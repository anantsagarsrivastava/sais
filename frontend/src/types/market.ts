export interface MarketFilters {
  crops: string[];
  states: string[];
  districts: string[];
  markets: string[];
  total_records: number;
  agmarknet_configured: boolean;
}

export interface MarketPriceRecord {
  id: string;
  crop_name: string;
  state: string;
  district: string | null;
  market_name: string | null;
  price_date: string;
  min_price: number | null;
  max_price: number | null;
  modal_price: number;
  unit: string;
  data_source: string;
  created_at: string;
}

export interface MarketPricesResponse {
  records: MarketPriceRecord[];
  summary: {
    latest_modal_price: number | null;
    avg_modal_price: number | null;
    min_observed: number | null;
    max_observed: number | null;
    period_change_pct: number | null;
  };
}

export interface MarketComparisonItem {
  market_name: string;
  district: string | null;
  state: string;
  latest_date: string;
  latest_modal_price: number;
  avg_modal_price: number;
  min_price: number | null;
  max_price: number | null;
  observations_count: number;
}

export interface MarketForecastPoint {
  date: string;
  modal_price: number;
  lower_bound: number | null;
  upper_bound: number | null;
  series_type: 'historical' | 'forecast' | string;
}

export interface MarketForecastResponse {
  forecast_available: boolean;
  reason: string | null;
  historical: MarketForecastPoint[];
  forecast: MarketForecastPoint[];
  model_note: string | null;
}

export interface MarketIngestionResult {
  inserted_count: number;
  skipped_duplicates: number;
  invalid_rows: number;
  data_source: string;
  message: string;
}
