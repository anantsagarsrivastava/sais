import { apiRequest } from '@/services/api';
import type {
  CropHistoryCreatePayload,
  CropHistoryItem,
  Farm,
  FarmCreatePayload,
  SoilInformation,
  SoilUpdatePayload,
  WeatherSnapshot,
} from '@/types/farm';

export const farmService = {
  listFarms(): Promise<Farm[]> {
    return apiRequest<Farm[]>('/farms', { method: 'GET', auth: true });
  },

  getFarm(farmId: string): Promise<Farm> {
    return apiRequest<Farm>(`/farms/${farmId}`, { method: 'GET', auth: true });
  },

  createFarm(payload: FarmCreatePayload): Promise<Farm> {
    return apiRequest<Farm>('/farms', {
      method: 'POST',
      auth: true,
      body: JSON.stringify(payload),
    });
  },

  updateFarm(farmId: string, payload: Partial<FarmCreatePayload>): Promise<Farm> {
    return apiRequest<Farm>(`/farms/${farmId}`, {
      method: 'PUT',
      auth: true,
      body: JSON.stringify(payload),
    });
  },

  deleteFarm(farmId: string): Promise<void> {
    return apiRequest<void>(`/farms/${farmId}`, {
      method: 'DELETE',
      auth: true,
    });
  },

  updateSoil(farmId: string, payload: SoilUpdatePayload): Promise<SoilInformation> {
    return apiRequest<SoilInformation>(`/farms/${farmId}/soil`, {
      method: 'PUT',
      auth: true,
      body: JSON.stringify(payload),
    });
  },

  addCropHistory(farmId: string, payload: CropHistoryCreatePayload): Promise<CropHistoryItem> {
    return apiRequest<CropHistoryItem>(`/farms/${farmId}/crop-history`, {
      method: 'POST',
      auth: true,
      body: JSON.stringify(payload),
    });
  },

  syncWeather(farmId: string): Promise<WeatherSnapshot> {
    return apiRequest<WeatherSnapshot>(`/farms/${farmId}/sync-weather`, {
      method: 'POST',
      auth: true,
    });
  },
};
