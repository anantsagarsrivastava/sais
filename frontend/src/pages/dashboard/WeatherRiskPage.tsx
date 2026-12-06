import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  CloudLightning,
  Thermometer,
  Droplets,
  CloudRain,
  Wind,
  RefreshCw,
  ShieldAlert,
  Loader2,
  AlertCircle,
  Info,
  CheckCircle2,
  Plus,
} from 'lucide-react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Cell,
} from 'recharts';
import { DashboardLayout } from '@/components/layout/DashboardLayout';
import { GlassCard } from '@/components/ui/GlassCard';
import { Button } from '@/components/ui/Button';
import { Skeleton } from '@/components/ui/Skeleton';
import { PageTransition } from '@/components/ui/PageTransition';
import { farmService } from '@/services/farmService';
import { weatherRiskService } from '@/services/weatherRiskService';
import { ApiRequestError } from '@/services/api';
import type { Farm } from '@/types/farm';
import type {
  FarmWeatherForecast,
  RiskFactorDetail,
  RiskPredictionResult,
} from '@/types/weatherRisk';

const levelBadgeClass = (level: string): string => {
  if (level === 'High') {
    return 'bg-red-500/15 text-red-300 border-red-500/30';
  }
  if (level === 'Medium') {
    return 'bg-amber-500/15 text-amber-300 border-amber-500/30';
  }
  return 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30';
};

const levelBarColor = (level: string): string => {
  if (level === 'High') return '#F87171';
  if (level === 'Medium') return '#FBBF24';
  return '#34D399';
};

export const WeatherRiskPage: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [farms, setFarms] = useState<Farm[]>([]);
  const [selectedFarmId, setSelectedFarmId] = useState<string>('');
  const [forecast, setForecast] = useState<FarmWeatherForecast | null>(null);
  const [analysis, setAnalysis] = useState<RiskPredictionResult | null>(null);
  const [history, setHistory] = useState<RiskPredictionResult[]>([]);

  const [loadingInit, setLoadingInit] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [syncingForecast, setSyncingForecast] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    const init = async () => {
      setLoadingInit(true);
      setError(null);
      try {
        const list = await farmService.listFarms();
        if (!active) return;
        setFarms(list);
        if (list.length > 0) {
          const paramFarmId = searchParams.get('farmId');
          const initialFarm =
            (paramFarmId && list.find((f) => f.id === paramFarmId)) || list[0];
          setSelectedFarmId(initialFarm.id);
          await loadFarmWeatherAndHistory(initialFarm.id, false);
        }
      } catch (err) {
        if (active) {
          setError(err instanceof Error ? err.message : 'Unable to load farms.');
        }
      } finally {
        if (active) setLoadingInit(false);
      }
    };
    void init();
    return () => {
      active = false;
    };
  }, []);

  const loadFarmWeatherAndHistory = async (farmId: string, sync: boolean) => {
    setError(null);
    try {
      const [hist, wx] = await Promise.all([
        weatherRiskService.getHistory(farmId),
        weatherRiskService.getFarmWeather(farmId, sync).catch(() => null),
      ]);
      setHistory(hist);
      setAnalysis(hist[0] || null);
      setForecast(wx);
    } catch (err) {
      setError(err instanceof ApiRequestError ? err.message : 'Unable to load weather.');
    }
  };

  const handleSelectFarm = async (farmId: string) => {
    setSelectedFarmId(farmId);
    setAnalysis(null);
    setForecast(null);
    await loadFarmWeatherAndHistory(farmId, false);
  };

  const handleRefreshForecast = async () => {
    if (!selectedFarmId) return;
    setSyncingForecast(true);
    setError(null);
    try {
      const wx = await weatherRiskService.getFarmWeather(selectedFarmId, true);
      setForecast(wx);
    } catch (err) {
      setError(
        err instanceof ApiRequestError ? err.message : 'Open-Meteo refresh failed.'
      );
    } finally {
      setSyncingForecast(false);
    }
  };

  const handleAnalyzeRisk = async () => {
    if (!selectedFarmId) return;
    setAnalyzing(true);
    setError(null);
    try {
      const result = await weatherRiskService.analyzeRisk(selectedFarmId, true);
      setAnalysis(result);
      setHistory((prev) => [result, ...prev]);
      const wx = await weatherRiskService.getFarmWeather(selectedFarmId, false).catch(() => null);
      if (wx) setForecast(wx);
    } catch (err) {
      setError(
        err instanceof ApiRequestError ? err.message : 'Risk analysis failed.'
      );
    } finally {
      setAnalyzing(false);
    }
  };

  const riskFactors: RiskFactorDetail[] = analysis
    ? [
        analysis.drought_risk,
        analysis.waterlogging_risk,
        analysis.heat_stress_risk,
        analysis.wind_damage_risk,
        analysis.fungal_condition_risk,
      ]
    : [];

  return (
    <DashboardLayout>
      <PageTransition>
        <div className="space-y-6">
          {/* Header */}
          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 pb-5 border-b border-white/[0.08]">
            <div>
              <p className="text-xs font-mono uppercase tracking-[0.16em] text-zinc-500">
                Module 5 — Open-Meteo Telemetry &amp; Stress Indicators
              </p>
              <h1 className="mt-1 font-display text-2xl sm:text-3xl font-bold text-zinc-50">
                Weather &amp; Risk Analysis
              </h1>
            </div>

            {farms.length > 0 && (
              <div className="flex flex-wrap items-center gap-2.5">
                <select
                  value={selectedFarmId}
                  onChange={(e) => void handleSelectFarm(e.target.value)}
                  aria-label="Select farm for weather analysis"
                  className="sais-input w-auto min-w-[210px]"
                >
                  {farms.map((f) => (
                    <option key={f.id} value={f.id}>
                      {f.farm_name} ({f.district})
                    </option>
                  ))}
                </select>
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={handleRefreshForecast}
                  disabled={syncingForecast}
                >
                  {syncingForecast ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <RefreshCw className="h-4 w-4" />
                  )}
                  Sync Forecast
                </Button>
                <Button
                  variant="primary"
                  size="sm"
                  onClick={handleAnalyzeRisk}
                  disabled={analyzing}
                >
                  {analyzing ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <ShieldAlert className="h-4 w-4" />
                  )}
                  Run Risk Analysis
                </Button>
              </div>
            )}
          </div>

          {error && (
            <div className="flex items-start gap-2.5 rounded-xl bg-red-500/10 border border-red-500/25 p-3.5 text-xs text-red-200">
              <AlertCircle className="h-4 w-4 text-red-400 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          {loadingInit ? (
            <Skeleton className="h-72 w-full" />
          ) : farms.length === 0 ? (
            <GlassCard className="p-10 text-center space-y-3">
              <CloudLightning className="h-8 w-8 text-zinc-500 mx-auto" />
              <h2 className="font-display text-lg font-semibold text-zinc-100">
                Add a farm to analyse weather risks
              </h2>
              <p className="text-xs text-zinc-400 max-w-md mx-auto">
                Weather and risk intelligence uses your farm&apos;s location, soil type, and
                irrigation availability from My Farm.
              </p>
              <Button variant="primary" size="sm" onClick={() => navigate('/farms')}>
                <Plus className="h-4 w-4" />
                Add Farm Profile
              </Button>
            </GlassCard>
          ) : (
            <>
              {/* Current Weather Metrics */}
              {forecast ? (
                <div className="grid grid-cols-2 sm:grid-cols-5 gap-3.5">
                  <GlassCard className="p-4">
                    <p className="text-xs text-zinc-400 flex items-center gap-1.5">
                      <Thermometer className="h-3.5 w-3.5 text-emerald-400" />
                      Temperature
                    </p>
                    <p className="mt-2 font-mono text-xl font-bold text-zinc-50">
                      {forecast.temperature_c.toFixed(1)}°C
                    </p>
                  </GlassCard>
                  <GlassCard className="p-4">
                    <p className="text-xs text-zinc-400 flex items-center gap-1.5">
                      <Droplets className="h-3.5 w-3.5 text-emerald-400" />
                      Humidity
                    </p>
                    <p className="mt-2 font-mono text-xl font-bold text-zinc-50">
                      {forecast.humidity_pct.toFixed(0)}%
                    </p>
                  </GlassCard>
                  <GlassCard className="p-4">
                    <p className="text-xs text-zinc-400 flex items-center gap-1.5">
                      <CloudRain className="h-3.5 w-3.5 text-zinc-300" />
                      Rainfall
                    </p>
                    <p className="mt-2 font-mono text-xl font-bold text-zinc-50">
                      {forecast.rainfall_mm.toFixed(1)} mm
                    </p>
                  </GlassCard>
                  <GlassCard className="p-4">
                    <p className="text-xs text-zinc-400 flex items-center gap-1.5">
                      <Wind className="h-3.5 w-3.5 text-zinc-300" />
                      Wind Speed
                    </p>
                    <p className="mt-2 font-mono text-xl font-bold text-zinc-50">
                      {forecast.wind_speed_kmh.toFixed(1)} km/h
                    </p>
                  </GlassCard>
                  <GlassCard className="p-4 col-span-2 sm:col-span-1">
                    <p className="text-xs text-zinc-400">Rain Probability</p>
                    <p className="mt-2 font-mono text-xl font-bold text-zinc-50">
                      {forecast.rain_probability_pct !== null
                        ? `${forecast.rain_probability_pct.toFixed(0)}%`
                        : '—'}
                    </p>
                  </GlassCard>
                </div>
              ) : (
                <GlassCard className="p-5 flex items-center justify-between gap-4">
                  <p className="text-xs text-zinc-400">
                    No cached weather snapshot yet for this farm. Click &ldquo;Sync Forecast&rdquo;
                    or &ldquo;Run Risk Analysis&rdquo;.
                  </p>
                </GlassCard>
              )}

              {/* Overall Risk Assessment & Methodology Disclaimer */}
              {analysis && (
                <div className="space-y-5">
                  <GlassCard className="p-6 space-y-4 border border-white/15">
                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                      <div>
                        <div className="flex items-center gap-2.5">
                          <span className="text-xs font-mono uppercase tracking-wider text-zinc-400">
                            Overall Agricultural Risk
                          </span>
                          <span className="rounded-md bg-white/[0.05] border border-white/10 px-2 py-0.5 text-[10px] font-mono text-zinc-400">
                            Rule-Based Prototype
                          </span>
                        </div>
                        <div className="mt-2 flex items-center gap-3">
                          <span
                            className={`rounded-lg border px-3 py-1 text-sm font-semibold ${levelBadgeClass(
                              analysis.overall_risk_level
                            )}`}
                          >
                            {analysis.overall_risk_level} Risk
                          </span>
                          <span className="font-mono text-2xl font-bold text-zinc-50">
                            {analysis.overall_risk_score.toFixed(1)} / 100
                          </span>
                        </div>
                      </div>
                      <p className="text-xs font-mono text-zinc-500">
                        Assessed {new Date(analysis.created_at).toLocaleString()}
                      </p>
                    </div>

                    <div className="flex items-start gap-2.5 rounded-xl bg-obsidian-950/70 border border-white/[0.08] p-3.5 text-xs text-zinc-400 leading-relaxed">
                      <Info className="h-4 w-4 text-zinc-400 shrink-0 mt-0.5" />
                      <span>{analysis.methodology_notice}</span>
                    </div>
                  </GlassCard>

                  {/* 5 Individual Risks + Score Bar Chart */}
                  <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
                    <div className="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 gap-3.5">
                      {riskFactors.map((rf) => (
                        <GlassCard key={rf.name} className="p-4 space-y-2">
                          <div className="flex items-center justify-between gap-2">
                            <h3 className="font-display text-sm font-semibold text-zinc-100">
                              {rf.name}
                            </h3>
                            <span
                              className={`rounded-md border px-2 py-0.5 text-[11px] font-mono ${levelBadgeClass(
                                rf.level
                              )}`}
                            >
                              {rf.level} ({rf.score})
                            </span>
                          </div>
                          <p className="text-xs text-zinc-400 leading-relaxed">
                            {rf.rationale}
                          </p>
                        </GlassCard>
                      ))}
                    </div>

                    <GlassCard className="lg:col-span-5 p-6 space-y-3">
                      <h3 className="font-display text-base font-semibold text-zinc-100">
                        Risk Score Breakdown (0–100)
                      </h3>
                      <div className="h-64 w-full">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart
                            data={riskFactors.map((r) => ({
                              name: r.name.replace(' Conditions', '').replace(' Risk', ''),
                              score: r.score,
                              level: r.level,
                            }))}
                            layout="vertical"
                            margin={{ left: 25, right: 16 }}
                          >
                            <CartesianGrid stroke="rgba(255,255,255,0.06)" horizontal={false} />
                            <XAxis type="number" domain={[0, 100]} stroke="#71717A" fontSize={11} />
                            <YAxis
                              type="category"
                              dataKey="name"
                              stroke="#D4D4D8"
                              fontSize={11}
                              width={110}
                            />
                            <Tooltip
                              contentStyle={{
                                backgroundColor: '#101114',
                                borderColor: 'rgba(255,255,255,0.12)',
                                borderRadius: '10px',
                                fontSize: '12px',
                              }}
                            />
                            <Bar dataKey="score" name="Risk Score" radius={[0, 6, 6, 0]}>
                              {riskFactors.map((entry) => (
                                <Cell
                                  key={entry.name}
                                  fill={levelBarColor(entry.level)}
                                />
                              ))}
                            </Bar>
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    </GlassCard>
                  </div>

                  {/* Recommended Precautions */}
                  <GlassCard className="p-6 space-y-3">
                    <h3 className="font-display text-base font-semibold text-zinc-100">
                      Recommended Precautions
                    </h3>
                    <ul className="space-y-2">
                      {analysis.recommendations.map((rec) => (
                        <li
                          key={rec}
                          className="flex items-start gap-2.5 text-xs text-zinc-300 leading-relaxed"
                        >
                          <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
                          <span>{rec}</span>
                        </li>
                      ))}
                    </ul>
                  </GlassCard>
                </div>
              )}

              {/* 7-Day Forecast Chart */}
              {forecast && forecast.daily_forecast.length > 0 && (
                <GlassCard className="p-6 space-y-3">
                  <div className="flex items-center justify-between">
                    <h3 className="font-display text-base font-semibold text-zinc-100">
                      7-Day Open-Meteo Forecast
                    </h3>
                    <span className="text-[11px] font-mono text-zinc-500">
                      Max/Min Temp (°C) &amp; Rainfall (mm)
                    </span>
                  </div>
                  <div className="h-60 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={forecast.daily_forecast}>
                        <defs>
                          <linearGradient id="wxMax" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="0%" stopColor="#34D399" stopOpacity={0.32} />
                            <stop offset="100%" stopColor="#34D399" stopOpacity={0} />
                          </linearGradient>
                        </defs>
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
                        <Area
                          type="monotone"
                          dataKey="temp_max_c"
                          name="Max Temp (°C)"
                          stroke="#34D399"
                          strokeWidth={2}
                          fill="url(#wxMax)"
                        />
                        <Area
                          type="monotone"
                          dataKey="temp_min_c"
                          name="Min Temp (°C)"
                          stroke="#A1A1AA"
                          strokeWidth={1.5}
                          fill="transparent"
                        />
                        <Area
                          type="monotone"
                          dataKey="rainfall_mm"
                          name="Rainfall (mm)"
                          stroke="#60A5FA"
                          strokeWidth={1.5}
                          fill="transparent"
                        />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                </GlassCard>
              )}

              {/* Past Assessments */}
              {history.length > 0 && (
                <GlassCard className="p-6 space-y-3">
                  <h3 className="font-display text-base font-semibold text-zinc-100">
                    Saved Risk Assessments
                  </h3>
                  <div className="space-y-2">
                    {history.slice(0, 5).map((item) => (
                      <div
                        key={item.id}
                        className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 rounded-xl bg-white/[0.02] border border-white/[0.06] px-4 py-3 text-xs"
                      >
                        <span className="font-medium text-zinc-100">
                          {item.overall_risk_level} Risk (Score: {item.overall_risk_score})
                        </span>
                        <span className="font-mono text-zinc-500">
                          {new Date(item.created_at).toLocaleString()}
                        </span>
                      </div>
                    ))}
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
