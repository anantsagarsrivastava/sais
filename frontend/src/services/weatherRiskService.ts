import { apiRequest } from '@/services/api';
import type {
  FarmWeatherForecast,
  RiskPredictionResult,
} from '@/types/weatherRisk';

export const weatherRiskService = {
  getFarmWeather(farmId: string, sync = true): Promise<FarmWeatherForecast> {
    return apiRequest<FarmWeatherForecast>(
      `/weather-risk/farm/${farmId}?sync=${sync}`,
      { method: 'GET', auth: true }
    );
  },

  analyzeRisk(farmId: string, refreshWeather = true): Promise<RiskPredictionResult> {
    return apiRequest<RiskPredictionResult>('/weather-risk/analyze', {
      method: 'POST',
      auth: true,
      body: JSON.stringify({
        farm_id: farmId,
        refresh_weather: refreshWeather,
      }),
    });
  },

  getHistory(farmId: string): Promise<RiskPredictionResult[]> {
    return apiRequest<RiskPredictionResult[]>(`/weather-risk/history/${farmId}`, {
      method: 'GET',
      auth: true,
    });
  },
};
