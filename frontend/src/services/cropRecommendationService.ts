import { apiRequest } from '@/services/api';
import type {
  CropModelInfo,
  CropPredictionPayload,
  CropPredictionResult,
} from '@/types/cropRecommendation';

export const cropRecommendationService = {
  predict(payload: CropPredictionPayload): Promise<CropPredictionResult> {
    return apiRequest<CropPredictionResult>('/crop-recommendation/predict', {
      method: 'POST',
      auth: true,
      body: JSON.stringify(payload),
    });
  },

  getModelInfo(): Promise<CropModelInfo> {
    return apiRequest<CropModelInfo>('/crop-recommendation/model-info', {
      method: 'GET',
      auth: true,
    });
  },

  getHistory(): Promise<CropPredictionResult[]> {
    return apiRequest<CropPredictionResult[]>('/crop-recommendation/history', {
      method: 'GET',
      auth: true,
    });
  },
};
