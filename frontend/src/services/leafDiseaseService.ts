import { apiRequest } from '@/services/api';
import type {
  DiseaseModelInfo,
  DiseasePredictionResult,
  KnowledgeBaseResponse,
} from '@/types/leafDisease';

export const leafDiseaseService = {
  predict(file: File, farmId?: string | null): Promise<DiseasePredictionResult> {
    const formData = new FormData();
    formData.append('file', file);
    if (farmId) {
      formData.append('farm_id', farmId);
    }
    return apiRequest<DiseasePredictionResult>('/leaf-disease/predict', {
      method: 'POST',
      auth: true,
      body: formData,
    });
  },

  getModelInfo(): Promise<DiseaseModelInfo> {
    return apiRequest<DiseaseModelInfo>('/leaf-disease/model-info', {
      method: 'GET',
      auth: true,
    });
  },

  getKnowledgeBase(): Promise<KnowledgeBaseResponse> {
    return apiRequest<KnowledgeBaseResponse>('/leaf-disease/knowledge-base', {
      method: 'GET',
      auth: true,
    });
  },

  getHistory(): Promise<DiseasePredictionResult[]> {
    return apiRequest<DiseasePredictionResult[]>('/leaf-disease/history', {
      method: 'GET',
      auth: true,
    });
  },
};
