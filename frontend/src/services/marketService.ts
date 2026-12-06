import { apiRequest } from '@/services/api';
import type {
  MarketComparisonItem,
  MarketFilters,
  MarketForecastResponse,
  MarketIngestionResult,
  MarketPricesResponse,
} from '@/types/market';

export const marketService = {
  getFilters(params?: {
    crop?: string;
    state?: string;
    district?: string;
  }): Promise<MarketFilters> {
    const qs = new URLSearchParams();
    if (params?.crop) qs.set('crop', params.crop);
    if (params?.state) qs.set('state', params.state);
    if (params?.district) qs.set('district', params.district);
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return apiRequest<MarketFilters>(`/market/filters${suffix}`, {
      method: 'GET',
      auth: true,
    });
  },

  getPrices(params?: {
    crop?: string;
    state?: string;
    district?: string;
    market?: string;
  }): Promise<MarketPricesResponse> {
    const qs = new URLSearchParams();
    if (params?.crop) qs.set('crop', params.crop);
    if (params?.state) qs.set('state', params.state);
    if (params?.district) qs.set('district', params.district);
    if (params?.market) qs.set('market', params.market);
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return apiRequest<MarketPricesResponse>(`/market/prices${suffix}`, {
      method: 'GET',
      auth: true,
    });
  },

  compareMarkets(crop: string, state?: string): Promise<MarketComparisonItem[]> {
    const qs = new URLSearchParams({ crop });
    if (state) qs.set('state', state);
    return apiRequest<MarketComparisonItem[]>(`/market/compare?${qs.toString()}`, {
      method: 'GET',
      auth: true,
    });
  },

  getForecast(params: {
    crop: string;
    state?: string;
    district?: string;
    market?: string;
  }): Promise<MarketForecastResponse> {
    const qs = new URLSearchParams({ crop: params.crop });
    if (params.state) qs.set('state', params.state);
    if (params.district) qs.set('district', params.district);
    if (params.market) qs.set('market', params.market);
    return apiRequest<MarketForecastResponse>(`/market/forecast?${qs.toString()}`, {
      method: 'GET',
      auth: true,
    });
  },

  syncAgmarknet(payload: {
    commodity?: string;
    state?: string;
    district?: string;
    market?: string;
    limit?: number;
  }): Promise<MarketIngestionResult> {
    return apiRequest<MarketIngestionResult>('/market/sync-agmarknet', {
      method: 'POST',
      auth: true,
      body: JSON.stringify(payload),
    });
  },
};
