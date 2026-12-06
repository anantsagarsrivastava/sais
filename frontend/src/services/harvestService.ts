import { apiRequest } from '@/services/api';
import type {
  HarvestModelInfo,
  HarvestPredictionResult,
  HarvestPredictPayload,
} from '@/types/harvest';

export const harvestService = {
  predict(payload: HarvestPredictPayload): Promise<HarvestPredictionResult> {
    return apiRequest<HarvestPredictionResult>('/harvest/predict', {
      method: 'POST',
      auth: true,
      body: JSON.stringify(payload),
    });
  },

  getModelInfo(): Promise<HarvestModelInfo> {
    return apiRequest<HarvestModelInfo>('/harvest/model-info', {
      method: 'GET',
      auth: true,
    });
  },

  getHistory(): Promise<HarvestPredictionResult[]> {
    return apiRequest<HarvestPredictionResult[]>('/harvest/history', {
      method: 'GET',
      auth: true,
    });
  },
};
