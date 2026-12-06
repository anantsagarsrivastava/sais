import React, { useCallback, useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  LineChart as LineChartIcon,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  Info,
  Loader2,
  TrendingUp,
  TrendingDown,
} from 'lucide-react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend,
} from 'recharts';
import { DashboardLayout } from '@/components/layout/DashboardLayout';
import { GlassCard } from '@/components/ui/GlassCard';
import { Button } from '@/components/ui/Button';
import { Skeleton } from '@/components/ui/Skeleton';
import { PageTransition } from '@/components/ui/PageTransition';
import { marketService } from '@/services/marketService';
import { ApiRequestError } from '@/services/api';
import type {
  MarketComparisonItem,
  MarketFilters,
  MarketForecastResponse,
  MarketPricesResponse,
} from '@/types/market';

export const MarketIntelligencePage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [filters, setFilters] = useState<MarketFilters | null>(null);
  const [selectedCrop, setSelectedCrop] = useState('');
  const [selectedState, setSelectedState] = useState('');
  const [selectedDistrict, setSelectedDistrict] = useState('');
  const [selectedMarket, setSelectedMarket] = useState('');

  const [pricesData, setPricesData] = useState<MarketPricesResponse | null>(null);
  const [comparison, setComparison] = useState<MarketComparisonItem[]>([]);
  const [forecast, setForecast] = useState<MarketForecastResponse | null>(null);

  const [loading, setLoading] = useState(true);
  const [syncingApi, setSyncingApi] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [toast, setToast] = useState<string | null>(null);

  const loadFiltersAndData = useCallback(
    async (crop?: string, state?: string, district?: string, market?: string) => {
      setError(null);
      try {
        const f = await marketService.getFilters({ crop, state, district });
        setFilters(f);

        const matchedFromList = crop
          ? f.crops.find((c) => c.toLowerCase() === crop.toLowerCase()) ||
            f.crops.find((c) => c.toLowerCase().includes(crop.toLowerCase()))
          : undefined;
        const activeCrop = matchedFromList || crop || f.crops[0] || '';
        if ((!crop && activeCrop) || (matchedFromList && matchedFromList !== crop)) {
          setSelectedCrop(activeCrop);
        }

        if (f.total_records === 0 || !activeCrop) {
          setPricesData({
            records: [],
            summary: {
              latest_modal_price: null,
              avg_modal_price: null,
              min_observed: null,
              max_observed: null,
              period_change_pct: null,
            },
          });
          setComparison([]);
          setForecast(null);
          return;
        }

        const [pRes, cmpRes, fcRes] = await Promise.all([
          marketService.getPrices({ crop: activeCrop, state, district, market }),
          marketService.compareMarkets(activeCrop, state),
          marketService.getForecast({ crop: activeCrop, state, district, market }),
        ]);
        setPricesData(pRes);
        setComparison(cmpRes);
        setForecast(fcRes);
      } catch (err) {
        setError(
          err instanceof ApiRequestError ? err.message : 'Unable to load market data.'
        );
      } finally {
        setLoading(false);
      }
    },
    []
  );

  useEffect(() => {
    const paramCrop = searchParams.get('crop')?.trim() || '';
    if (paramCrop) {
      setSelectedCrop(paramCrop);
      void loadFiltersAndData(paramCrop);
    } else {
      void loadFiltersAndData();
    }
  }, [loadFiltersAndData, searchParams]);

  const handleFilterChange = (
    nextCrop: string,
    nextState: string,
    nextDistrict: string,
    nextMarket: string
  ) => {
    setSelectedCrop(nextCrop);
    setSelectedState(nextState);
    setSelectedDistrict(nextDistrict);
    setSelectedMarket(nextMarket);
    void loadFiltersAndData(
      nextCrop || undefined,
      nextState || undefined,
      nextDistrict || undefined,
      nextMarket || undefined
    );
  };

  const handleRefreshMarketData = async () => {
    setSyncingApi(true);
    setError(null);
    setToast(null);
    try {
      const res = await marketService.syncAgmarknet({
        commodity: selectedCrop || undefined,
        state: selectedState || undefined,
        district: selectedDistrict || undefined,
        market: selectedMarket || undefined,
        limit: 150,
      });
      setToast(res.message);
      await loadFiltersAndData(
        selectedCrop || undefined,
        selectedState || undefined,
        selectedDistrict || undefined,
        selectedMarket || undefined
      );
    } catch (err) {
      setError(
        err instanceof ApiRequestError ? err.message : 'Agmarknet sync failed.'
      );
    } finally {
      setSyncingApi(false);
    }
  };

  const combinedChartData: Array<{
    date: string;
    historical_modal?: number;
    forecast_modal?: number;
  }> = [];
  if (forecast) {
    forecast.historical.forEach((pt) => {
      combinedChartData.push({
        date: pt.date,
        historical_modal: pt.modal_price,
      });
    });
    if (forecast.forecast.length > 0 && forecast.historical.length > 0) {
      const lastHist = forecast.historical[forecast.historical.length - 1];
      combinedChartData[combinedChartData.length - 1].forecast_modal = lastHist.modal_price;
      forecast.forecast.forEach((pt) => {
        combinedChartData.push({
          date: pt.date,
          forecast_modal: pt.modal_price,
        });
      });
    }
  }

  return (
    <DashboardLayout>
      <PageTransition>
        <div className="space-y-6">
          {/* Header */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-5 border-b border-white/[0.08]">
            <div>
              <p className="text-xs font-mono uppercase tracking-[0.16em] text-zinc-500">
                Module 6 — Authentic Mandi Prices &amp; Forecasting
              </p>
              <h1 className="mt-1 font-display text-2xl sm:text-3xl font-bold text-zinc-50">
                Crop Market Intelligence
              </h1>
            </div>

            {filters?.agmarknet_configured && (
              <Button
                variant="primary"
                size="sm"
                onClick={handleRefreshMarketData}
                disabled={syncingApi}
              >
                {syncingApi ? (
                  <Loader2 className="h-3.5 w-3.5 animate-spin" />
                ) : (
                  <RefreshCw className="h-3.5 w-3.5" />
                )}
                Refresh Market Data
              </Button>
            )}
          </div>

          {error && (
            <div className="flex items-start gap-2.5 rounded-xl bg-red-500/10 border border-red-500/25 p-3.5 text-xs text-red-200">
              <AlertCircle className="h-4 w-4 text-red-400 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          {toast && (
            <div className="flex items-start gap-2.5 rounded-xl bg-white/[0.04] border border-white/15 p-3.5 text-xs text-zinc-200">
              <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
              <span>{toast}</span>
            </div>
          )}

          {loading ? (
            <Skeleton className="h-80 w-full" />
          ) : !filters || filters.total_records === 0 ? (
            <GlassCard className="p-10 text-center space-y-4">
              <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl bg-white/[0.04] border border-white/10 text-zinc-300">
                <LineChartIcon className="h-5 w-5" />
              </div>
              <div className="space-y-2 max-w-lg mx-auto">
                <h2 className="font-display text-xl font-semibold text-zinc-100">
                  {filters?.agmarknet_configured
                    ? 'Ready to fetch authentic Agmarknet prices'
                    : 'Market data feed not configured on server'}
                </h2>
                <p className="text-xs text-zinc-400 leading-relaxed">
                  {filters?.agmarknet_configured
                    ? 'The Agmarknet API key is connected in the backend. Click below to pull live mandi records into PostgreSQL.'
                    : 'Add DATA_GOV_IN_API_KEY in the server .env file and restart the backend to enable automatic background Agmarknet syncing.'}
                </p>
              </div>
              {filters?.agmarknet_configured && (
                <Button
                  variant="primary"
                  size="sm"
                  onClick={handleRefreshMarketData}
                  disabled={syncingApi}
                >
                  {syncingApi ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <RefreshCw className="h-4 w-4" />
                  )}
                  Fetch Live Mandi Prices
                </Button>
              )}
            </GlassCard>
          ) : (
            <>
              {/* Cascading Filters */}
              <GlassCard className="p-4">
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
                  <div>
                    <label className="block text-[11px] font-mono uppercase text-zinc-500 mb-1">
                      Crop
                    </label>
                    <select
                      value={selectedCrop}
                      onChange={(e) => handleFilterChange(e.target.value, '', '', '')}
                      className="sais-input"
                    >
                      {filters.crops.map((c) => (
                        <option key={c} value={c}>
                          {c}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-[11px] font-mono uppercase text-zinc-500 mb-1">
                      State
                    </label>
                    <select
                      value={selectedState}
                      onChange={(e) =>
                        handleFilterChange(selectedCrop, e.target.value, '', '')
                      }
                      className="sais-input"
                    >
                      <option value="">All States</option>
                      {filters.states.map((s) => (
                        <option key={s} value={s}>
                          {s}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-[11px] font-mono uppercase text-zinc-500 mb-1">
                      District
                    </label>
                    <select
                      value={selectedDistrict}
                      onChange={(e) =>
                        handleFilterChange(
                          selectedCrop,
                          selectedState,
                          e.target.value,
                          ''
                        )
                      }
                      className="sais-input"
                    >
                      <option value="">All Districts</option>
                      {filters.districts.map((d) => (
                        <option key={d} value={d}>
                          {d}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-[11px] font-mono uppercase text-zinc-500 mb-1">
                      Market
                    </label>
                    <select
                      value={selectedMarket}
                      onChange={(e) =>
                        handleFilterChange(
                          selectedCrop,
                          selectedState,
                          selectedDistrict,
                          e.target.value
                        )
                      }
                      className="sais-input"
                    >
                      <option value="">All Markets</option>
                      {filters.markets.map((m) => (
                        <option key={m} value={m}>
                          {m}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
              </GlassCard>

              {/* Price Summary Cards */}
              {pricesData && (
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                  <GlassCard className="p-4">
                    <p className="text-xs text-zinc-400">Latest Modal Price</p>
                    <p className="mt-2 font-mono text-2xl font-bold text-zinc-50">
                      {pricesData.summary.latest_modal_price !== null
                        ? `₹${pricesData.summary.latest_modal_price}`
                        : '—'}
                    </p>
                    <p className="text-[11px] text-zinc-500 mt-1">INR / Quintal</p>
                  </GlassCard>
                  <GlassCard className="p-4">
                    <p className="text-xs text-zinc-400">Minimum Observed</p>
                    <p className="mt-2 font-mono text-2xl font-bold text-zinc-50">
                      {pricesData.summary.min_observed !== null
                        ? `₹${pricesData.summary.min_observed}`
                        : '—'}
                    </p>
                  </GlassCard>
                  <GlassCard className="p-4">
                    <p className="text-xs text-zinc-400">Maximum Observed</p>
                    <p className="mt-2 font-mono text-2xl font-bold text-zinc-50">
                      {pricesData.summary.max_observed !== null
                        ? `₹${pricesData.summary.max_observed}`
                        : '—'}
                    </p>
                  </GlassCard>
                  <GlassCard className="p-4">
                    <p className="text-xs text-zinc-400">Period Movement</p>
                    <div className="mt-2 flex items-center gap-1.5 font-mono text-2xl font-bold text-zinc-50">
                      {pricesData.summary.period_change_pct !== null ? (
                        <>
                          {pricesData.summary.period_change_pct >= 0 ? (
                            <TrendingUp className="h-5 w-5 text-emerald-400" />
                          ) : (
                            <TrendingDown className="h-5 w-5 text-red-400" />
                          )}
                          <span>{pricesData.summary.period_change_pct}%</span>
                        </>
                      ) : (
                        '—'
                      )}
                    </div>
                  </GlassCard>
                </div>
              )}

              {/* Historical + Forecast Chart */}
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
                <GlassCard className="lg:col-span-7 p-6 space-y-3">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <h2 className="font-display text-base font-semibold text-zinc-100">
                      Historical Prices vs. Forecast ({selectedCrop})
                    </h2>
                    <span className="text-[11px] font-mono text-zinc-500">
                      Solid = Observed &bull; Dashed = Forecast
                    </span>
                  </div>

                  {combinedChartData.length > 0 ? (
                    <div className="h-64 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <LineChart data={combinedChartData}>
                          <CartesianGrid stroke="rgba(255,255,255,0.06)" vertical={false} />
                          <XAxis dataKey="date" stroke="#71717A" fontSize={11} />
                          <YAxis stroke="#71717A" fontSize={11} />
                          <Tooltip
                            contentStyle={{
                              backgroundColor: '#101114',
                              borderColor: 'rgba(255,255,255,0.12)',
                              borderRadius: '10px',
                              fontSize: '12px',
                            }}
                          />
                          <Legend />
                          <Line
                            type="monotone"
                            dataKey="historical_modal"
                            name="Historical Modal (Observed)"
                            stroke="#34D399"
                            strokeWidth={2.2}
                            dot={{ r: 2.5 }}
                          />
                          <Line
                            type="monotone"
                            dataKey="forecast_modal"
                            name="Forecasted Modal (Projected)"
                            stroke="#FBBF24"
                            strokeWidth={2}
                            strokeDasharray="6 4"
                            dot={{ r: 2.5 }}
                          />
                        </LineChart>
                      </ResponsiveContainer>
                    </div>
                  ) : (
                    <p className="text-xs text-zinc-500 py-8 text-center">
                      No time-series points matched the selected filters.
                    </p>
                  )}

                  {forecast && (
                    <div className="flex items-start gap-2 rounded-xl bg-obsidian-950/70 border border-white/[0.08] p-3 text-xs text-zinc-400">
                      <Info className="h-4 w-4 text-zinc-400 shrink-0 mt-0.5" />
                      <span>
                        {forecast.forecast_available
                          ? forecast.model_note
                          : forecast.reason}
                      </span>
                    </div>
                  )}
                </GlassCard>

                {/* Market Comparison Chart */}
                <GlassCard className="lg:col-span-5 p-6 space-y-3">
                  <h2 className="font-display text-base font-semibold text-zinc-100">
                    Market Comparison ({selectedCrop})
                  </h2>
                  {comparison.length > 0 ? (
                    <div className="h-64 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={comparison.slice(0, 8)}>
                          <CartesianGrid stroke="rgba(255,255,255,0.06)" vertical={false} />
                          <XAxis dataKey="market_name" stroke="#71717A" fontSize={11} />
                          <YAxis stroke="#71717A" fontSize={11} />
                          <Tooltip
                            contentStyle={{
                              backgroundColor: '#101114',
                              borderColor: 'rgba(255,255,255,0.12)',
                              borderRadius: '10px',
                              fontSize: '12px',
                            }}
                          />
                          <Bar
                            dataKey="latest_modal_price"
                            name="Latest Modal"
                            fill="#D4D4D8"
                            radius={[6, 6, 0, 0]}
                          />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  ) : (
                    <p className="text-xs text-zinc-500 py-8 text-center">
                      No markets available to compare.
                    </p>
                  )}
                </GlassCard>
              </div>

              {/* Historical Records Table */}
              {pricesData && pricesData.records.length > 0 && (
                <GlassCard className="p-6 space-y-3">
                  <h3 className="font-display text-base font-semibold text-zinc-100">
                    Observed Price Records ({pricesData.records.length})
                  </h3>
                  <div className="overflow-x-auto max-h-72 overflow-y-auto">
                    <table className="w-full text-left text-xs">
                      <thead className="sticky top-0 bg-obsidian-900 border-b border-white/[0.08] text-zinc-400 font-mono">
                        <tr>
                          <th className="py-2 pr-4">Date</th>
                          <th className="py-2 pr-4">Market</th>
                          <th className="py-2 pr-4">District / State</th>
                          <th className="py-2 pr-4">Min</th>
                          <th className="py-2 pr-4">Max</th>
                          <th className="py-2 pr-4">Modal</th>
                          <th className="py-2">Source</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-white/[0.06]">
                        {pricesData.records.slice().reverse().slice(0, 40).map((r) => (
                          <tr key={r.id}>
                            <td className="py-2 pr-4 font-mono text-zinc-300">{r.price_date}</td>
                            <td className="py-2 pr-4 text-zinc-100">{r.market_name || '—'}</td>
                            <td className="py-2 pr-4 text-zinc-400">
                              {[r.district, r.state].filter(Boolean).join(', ')}
                            </td>
                            <td className="py-2 pr-4 font-mono text-zinc-300">
                              {r.min_price ?? '—'}
                            </td>
                            <td className="py-2 pr-4 font-mono text-zinc-300">
                              {r.max_price ?? '—'}
                            </td>
                            <td className="py-2 pr-4 font-mono font-semibold text-emerald-400">
                              {r.modal_price}
                            </td>
                            <td className="py-2 font-mono text-zinc-500">{r.data_source}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </GlassCard>
              )}
            </>
          )}
        </div>
      </PageTransition>
    </DashboardLayout>
  );
};
