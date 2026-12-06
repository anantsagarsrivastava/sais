import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  MapPin,
  Thermometer,
  Droplets,
  CloudRain,
  Sprout,
  ShieldAlert,
  CalendarClock,
  Layers,
  CloudLightning,
  LineChart as LineChartIcon,
  ScanSearch,
  Sparkles,
  Plus,
  AlertCircle,
  Info,
  AlertTriangle,
  CheckCircle2,
} from 'lucide-react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import { DashboardLayout } from '@/components/layout/DashboardLayout';
import { GlassCard } from '@/components/ui/GlassCard';
import { Button } from '@/components/ui/Button';
import { AnimatedCounter } from '@/components/ui/AnimatedCounter';
import { Skeleton } from '@/components/ui/Skeleton';
import { PageTransition } from '@/components/ui/PageTransition';
import { dashboardService } from '@/services/dashboardService';
import type { DashboardSummary, InsightItem } from '@/types/farm';
import { useAuth } from '@/context/AuthContext';

const quickActions = [
  { label: 'Recommend a Crop', to: '/crop-recommendation', icon: Sprout },
  { label: 'Analyse Weather Risk', to: '/weather-risk', icon: CloudLightning },
  { label: 'Check Market Prices', to: '/market', icon: LineChartIcon },
  { label: 'Predict Harvest', to: '/harvest', icon: CalendarClock },
  { label: 'Detect Leaf Disease', to: '/leaf-disease', icon: ScanSearch },
];

const INSIGHT_ROUTES: Record<string, string> = {
  'My Farm': '/farms',
  'Weather & Risk': '/weather-risk',
  'Crop Recommendation': '/crop-recommendation',
  'Harvest Prediction': '/harvest',
  'Market Intelligence': '/market',
  'Leaf Disease Detection': '/leaf-disease',
};

const ChartEmptyState: React.FC<{
  title: string;
  description: string;
  actionLabel?: string;
  onAction?: () => void;
}> = ({ title, description, actionLabel, onAction }) => (
  <div className="h-56 flex flex-col items-center justify-center text-center px-4 border border-dashed border-white/10 rounded-xl bg-obsidian-950/40">
    <p className="text-sm font-medium text-zinc-200">{title}</p>
    <p className="mt-1 text-xs text-zinc-500 max-w-xs leading-relaxed">{description}</p>
    {actionLabel && onAction && (
      <Button variant="secondary" size="sm" onClick={onAction} className="mt-3">
        {actionLabel}
      </Button>
    )}
  </div>
);

export const DashboardPage: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [insights, setInsights] = useState<InsightItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    const loadDashboard = async () => {
      setLoading(true);
      setError(null);
      try {
        const [summaryData, insightsData] = await Promise.all([
          dashboardService.getSummary(),
          dashboardService.getInsights(),
        ]);
        if (!active) return;
        setSummary(summaryData);
        setInsights(insightsData);
      } catch (err) {
        if (!active) return;
        setError(err instanceof Error ? err.message : 'Unable to load dashboard.');
      } finally {
        if (active) setLoading(false);
      }
    };
    void loadDashboard();
    return () => {
      active = false;
    };
  }, []);

  const totalPredictions =
    summary?.historical_predictions.reduce((acc, item) => acc + item.count, 0) ?? 0;

  return (
    <DashboardLayout>
      <PageTransition>
        <div className="space-y-8">
          {/* Header Section */}
          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-5 pb-6 border-b border-white/[0.08]">
            <div>
              <p className="text-xs font-mono uppercase tracking-[0.16em] text-zinc-500">
                Agricultural Intelligence Workspace
              </p>
              <h1 className="mt-1.5 font-display text-2xl sm:text-3xl font-bold text-zinc-50">
                Welcome back, {summary?.farmer_name || user?.full_name}
              </h1>

              {/* Farm Location, Area, Crop, Weather Telemetry Strip */}
              <div className="mt-3 flex flex-wrap items-center gap-x-5 gap-y-2 text-xs text-zinc-400">
                <span className="inline-flex items-center gap-1.5">
                  <MapPin className="h-3.5 w-3.5 text-zinc-500" />
                  {summary?.primary_location || user?.location || 'Location not set'}
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <Layers className="h-3.5 w-3.5 text-zinc-500" />
                  {summary ? `${summary.total_farm_area_hectares} ha` : '0 ha'}
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <Sprout className="h-3.5 w-3.5 text-zinc-500" />
                  {summary?.current_crop || 'No active crop'}
                </span>
                {summary?.current_weather ? (
                  <>
                    <span className="inline-flex items-center gap-1.5 text-zinc-200">
                      <Thermometer className="h-3.5 w-3.5 text-emerald-400" />
                      {summary.current_weather.temperature_c.toFixed(1)}°C
                    </span>
                    <span className="inline-flex items-center gap-1.5 text-zinc-200">
                      <Droplets className="h-3.5 w-3.5 text-emerald-400" />
                      {summary.current_weather.humidity_pct.toFixed(0)}% Humidity
                    </span>
                    <span className="inline-flex items-center gap-1.5 text-zinc-200">
                      <CloudRain className="h-3.5 w-3.5 text-emerald-400" />
                      {summary.current_weather.rainfall_mm.toFixed(1)} mm Rain
                    </span>
                  </>
                ) : (
                  <span className="text-zinc-500">
                    Weather: Add a farm &amp; sync Open-Meteo
                  </span>
                )}
              </div>
            </div>

            <div className="flex items-center gap-3 shrink-0">
              <Button variant="primary" size="sm" onClick={() => navigate('/farms')}>
                <Plus className="h-4 w-4" />
                Manage Farms
              </Button>
            </div>
          </div>

          {error && (
            <div className="flex items-start gap-2.5 rounded-xl bg-red-500/10 border border-red-500/25 p-4 text-xs text-red-200">
              <AlertCircle className="h-4 w-4 text-red-400 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          {/* 4 Statistics Cards */}
          {loading ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
              {Array.from({ length: 4 }).map((_, i) => (
                <Skeleton key={i} className="h-32 w-full" />
              ))}
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
              <GlassCard hoverable className="p-5">
                <div className="flex items-center justify-between text-xs text-zinc-400">
                  <span>Total Farm Area</span>
                  <Layers className="h-4 w-4 text-zinc-500" />
                </div>
                <div className="mt-3 text-2xl font-bold text-zinc-50">
                  <AnimatedCounter
                    target={summary?.total_farm_area_hectares ?? 0}
                    decimals={2}
                    suffix=" ha"
                  />
                </div>
                <p className="mt-1.5 text-xs text-zinc-500">
                  Across {summary?.total_farms ?? 0}{' '}
                  {summary?.total_farms === 1 ? 'registered farm' : 'registered farms'}
                </p>
              </GlassCard>

              <GlassCard hoverable className="p-5">
                <div className="flex items-center justify-between text-xs text-zinc-400">
                  <span>Current Crop</span>
                  <Sprout className="h-4 w-4 text-zinc-500" />
                </div>
                <div className="mt-3 text-2xl font-bold text-zinc-50 truncate">
                  {summary?.current_crop || 'Not set'}
                </div>
                <p className="mt-1.5 text-xs text-zinc-500">
                  {summary?.current_crop
                    ? 'Active cultivation on primary farm'
                    : 'Set current crop in My Farm'}
                </p>
              </GlassCard>

              <GlassCard hoverable className="p-5">
                <div className="flex items-center justify-between text-xs text-zinc-400">
                  <span>Weather Risk Level</span>
                  <ShieldAlert className="h-4 w-4 text-zinc-500" />
                </div>
                <div className="mt-3 text-2xl font-bold text-zinc-50">
                  {summary?.weather_risk_level || 'Not analysed'}
                </div>
                <p className="mt-1.5 text-xs text-zinc-500">
                  {summary?.weather_risk_level
                    ? 'Latest persisted risk assessment'
                    : 'Run Weather & Risk Analysis'}
                </p>
              </GlassCard>

              <GlassCard hoverable className="p-5">
                <div className="flex items-center justify-between text-xs text-zinc-400">
                  <span>Next Expected Harvest</span>
                  <CalendarClock className="h-4 w-4 text-zinc-500" />
                </div>
                <div className="mt-3 text-2xl font-bold text-zinc-50">
                  {summary?.next_expected_harvest_date || 'No estimate'}
                </div>
                <p className="mt-1.5 text-xs text-zinc-500">
                  {summary?.next_expected_harvest_crop
                    ? `Crop: ${summary.next_expected_harvest_crop}`
                    : 'Run Harvest Prediction module'}
                </p>
              </GlassCard>
            </div>
          )}

          {/* Quick Actions */}
          <section className="space-y-3">
            <h2 className="font-display text-sm font-semibold uppercase tracking-wider text-zinc-400">
              Quick Actions
            </h2>
            <div className="flex flex-wrap gap-2.5">
              {quickActions.map((action) => {
                const Icon = action.icon;
                return (
                  <Button
                    key={action.label}
                    variant="secondary"
                    size="sm"
                    onClick={() => navigate(action.to)}
                  >
                    <Icon className="h-4 w-4 text-emerald-400" />
                    {action.label}
                  </Button>
                );
              })}
            </div>
          </section>

          {/* AI Agricultural Insights */}
          <GlassCard className="p-6 space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <Sparkles className="h-4 w-4 text-emerald-400" />
                <h2 className="font-display text-lg font-semibold text-zinc-100">
                  AI Agricultural Insights
                </h2>
              </div>
              <span className="text-[11px] font-mono text-zinc-500">
                Derived strictly from your real farm &amp; model records
              </span>
            </div>

            {loading ? (
              <Skeleton className="h-24 w-full" />
            ) : insights.length === 0 ? (
              <div className="rounded-xl border border-dashed border-white/10 bg-obsidian-950/40 p-6 text-center space-y-2">
                <p className="text-sm font-medium text-zinc-200">
                  No insights available yet
                </p>
                <p className="text-xs text-zinc-500 max-w-lg mx-auto leading-relaxed">
                  Add your first farm profile with soil metrics and sync live Open-Meteo weather
                  to unlock real-time insights here.
                </p>
                <Button
                  variant="primary"
                  size="sm"
                  onClick={() => navigate('/farms')}
                  className="mt-2"
                >
                  Add Farm Profile
                </Button>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
                {insights.map((item, idx) => {
                  const targetRoute = INSIGHT_ROUTES[item.source_module] || '/farms';
                  return (
                    <div
                      key={`${item.title}-${idx}`}
                      role="button"
                      tabIndex={0}
                      onClick={() => navigate(targetRoute)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter' || e.key === ' ') {
                          e.preventDefault();
                          navigate(targetRoute);
                        }
                      }}
                      className="rounded-xl bg-obsidian-950/70 border border-white/[0.08] hover:border-white/25 hover:bg-white/[0.04] transition-colors cursor-pointer p-4 space-y-1.5 focus:outline-none focus:ring-1 focus:ring-white/30"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="inline-flex items-center gap-1.5 text-xs font-medium text-zinc-200">
                          {item.severity === 'warning' ? (
                            <AlertTriangle className="h-3.5 w-3.5 text-amber-400" />
                          ) : item.severity === 'positive' ? (
                            <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                          ) : (
                            <Info className="h-3.5 w-3.5 text-zinc-400" />
                          )}
                          {item.title}
                        </span>
                        <span className="text-[10px] font-mono text-zinc-400">
                          {item.source_module} &rarr;
                        </span>
                      </div>
                      <p className="text-xs text-zinc-400 leading-relaxed">{item.message}</p>
                    </div>
                  );
                })}
              </div>
            )}
          </GlassCard>

          {/* 4 Interactive Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {/* 1. Weather Trends */}
            <GlassCard className="p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="font-display text-base font-semibold text-zinc-100">
                  Weather Trends (7-Day Open-Meteo)
                </h3>
                <span className="text-[11px] font-mono text-zinc-500">°C / mm</span>
              </div>
              {summary && summary.weather_trends.length > 0 ? (
                <div className="h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={summary.weather_trends}>
                      <defs>
                        <linearGradient id="tempGrad" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="0%" stopColor="#10B981" stopOpacity={0.35} />
                          <stop offset="100%" stopColor="#10B981" stopOpacity={0} />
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
                        fill="url(#tempGrad)"
                      />
                      <Area
                        type="monotone"
                        dataKey="rainfall_mm"
                        name="Rainfall (mm)"
                        stroke="#A1A1AA"
                        strokeWidth={1.5}
                        fill="transparent"
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <ChartEmptyState
                  title="No weather telemetry synced yet"
                  description="Add a farm with your location and sync live Open-Meteo weather to plot 7-day temperature and rainfall trends."
                  actionLabel="Go to My Farm"
                  onAction={() => navigate('/farms')}
                />
              )}
            </GlassCard>

            {/* 2. Crop Performance */}
            <GlassCard className="p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="font-display text-base font-semibold text-zinc-100">
                  Crop Performance (Recorded Yields)
                </h3>
                <span className="text-[11px] font-mono text-zinc-500">kg/ha</span>
              </div>
              {summary && summary.crop_performance.length > 0 ? (
                <div className="h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={summary.crop_performance}>
                      <CartesianGrid stroke="rgba(255,255,255,0.06)" vertical={false} />
                      <XAxis dataKey="label" stroke="#71717A" fontSize={11} />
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
                        dataKey="yield_kg_per_ha"
                        name="Actual Yield (kg/ha)"
                        fill="#D4D4D8"
                        radius={[6, 6, 0, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <ChartEmptyState
                  title="No crop harvest yields logged"
                  description="Record past crop seasons and actual yields in My Farm to visualize crop performance over time."
                  actionLabel="Log Crop History"
                  onAction={() => navigate('/farms')}
                />
              )}
            </GlassCard>

            {/* 3. Market Price Trends */}
            <GlassCard className="p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="font-display text-base font-semibold text-zinc-100">
                  Market Price Trends
                </h3>
                <span className="text-[11px] font-mono text-zinc-500">Modal Price</span>
              </div>
              {summary && summary.market_price_trends.length > 0 ? (
                <div className="h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={summary.market_price_trends}>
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
                      <Line
                        type="monotone"
                        dataKey="modal_price"
                        name="Modal Price"
                        stroke="#34D399"
                        strokeWidth={2}
                        dot={false}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <ChartEmptyState
                  title="No market price records loaded"
                  description="Market price trends will appear once real Agmarknet or uploaded mandi CSV records are loaded in Market Intelligence (Phase 8)."
                  actionLabel="Open Market Module"
                  onAction={() => navigate('/market')}
                />
              )}
            </GlassCard>

            {/* 4. Historical Predictions */}
            <GlassCard className="p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="font-display text-base font-semibold text-zinc-100">
                  Historical Predictions by Module
                </h3>
                <span className="text-[11px] font-mono text-zinc-500">
                  {totalPredictions} total
                </span>
              </div>
              {totalPredictions > 0 && summary ? (
                <div className="h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={summary.historical_predictions}>
                      <CartesianGrid stroke="rgba(255,255,255,0.06)" vertical={false} />
                      <XAxis dataKey="module" stroke="#71717A" fontSize={11} />
                      <YAxis allowDecimals={false} stroke="#71717A" fontSize={11} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: '#101114',
                          borderColor: 'rgba(255,255,255,0.12)',
                          borderRadius: '10px',
                          fontSize: '12px',
                        }}
                      />
                      <Bar
                        dataKey="count"
                        name="Saved Predictions"
                        fill="#10B981"
                        radius={[6, 6, 0, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <ChartEmptyState
                  title="No predictions saved yet"
                  description="Once you run Crop Recommendation, Risk Analysis, Harvest Prediction, or Leaf Disease Detection, your saved runs will chart here."
                  actionLabel="View History"
                  onAction={() => navigate('/history')}
                />
              )}
            </GlassCard>
          </div>
        </div>
      </PageTransition>
    </DashboardLayout>
  );
};
