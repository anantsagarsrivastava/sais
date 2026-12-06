import { apiRequest } from '@/services/api';
import type {
  DashboardSummary,
  InsightItem,
  PredictionHistoryItem,
} from '@/types/farm';

export const dashboardService = {
  getSummary(): Promise<DashboardSummary> {
    return apiRequest<DashboardSummary>('/dashboard/summary', {
      method: 'GET',
      auth: true,
    });
  },

  getInsights(): Promise<InsightItem[]> {
    return apiRequest<InsightItem[]>('/dashboard/insights', {
      method: 'GET',
      auth: true,
    });
  },

  getPredictionHistory(module?: string): Promise<PredictionHistoryItem[]> {
    const query = module ? `?module=${encodeURIComponent(module)}` : '';
    return apiRequest<PredictionHistoryItem[]>(`/predictions/history${query}`, {
      method: 'GET',
      auth: true,
    });
  },
};
