import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  CalendarClock,
  Sparkles,
  AlertCircle,
  Loader2,
  BarChart3,
  Info,
  CheckCircle2,
  Scale,
} from 'lucide-react';
import { DashboardLayout } from '@/components/layout/DashboardLayout';
import { GlassCard } from '@/components/ui/GlassCard';
import { Button } from '@/components/ui/Button';
import { Skeleton } from '@/components/ui/Skeleton';
import { PageTransition } from '@/components/ui/PageTransition';
import { farmService } from '@/services/farmService';
import { harvestService } from '@/services/harvestService';
import { ApiRequestError } from '@/services/api';
import type { Farm } from '@/types/farm';
import type {
  HarvestModelInfo,
  HarvestPredictionResult,
} from '@/types/harvest';

export const HarvestPredictionPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [farms, setFarms] = useState<Farm[]>([]);
  const [inputMode, setInputMode] = useState<'farm' | 'manual'>('manual');
  const [selectedFarmId, setSelectedFarmId] = useState('');

  const [cropType, setCropType] = useState('');
  const [sowingDate, setSowingDate] = useState('');
  const [countryArea, setCountryArea] = useState('India');
  const [avgTemp, setAvgTemp] = useState('');
  const [annualRain, setAnnualRain] = useState('1100');
  const [irrigation, setIrrigation] = useState('');
  const [soilPh, setSoilPh] = useState('');

  const [result, setResult] = useState<HarvestPredictionResult | null>(null);
  const [modelInfo, setModelInfo] = useState<HarvestModelInfo | null>(null);
  const [history, setHistory] = useState<HarvestPredictionResult[]>([]);
  const [loadingInit, setLoadingInit] = useState(true);
  const [predicting, setPredicting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    const init = async () => {
      setLoadingInit(true);
      try {
        const [farmList, info, hist] = await Promise.all([
          farmService.listFarms(),
          harvestService.getModelInfo(),
          harvestService.getHistory(),
        ]);
        if (!active) return;
        setFarms(farmList);
        setModelInfo(info);
        setHistory(hist);
        if (farmList.length > 0) {
          const paramFarmId = searchParams.get('farmId');
          const initialFarm =
            (paramFarmId && farmList.find((f) => f.id === paramFarmId)) || farmList[0];
          setSelectedFarmId(initialFarm.id);
          setInputMode('farm');
          prefillFromFarm(initialFarm);
        }
        const paramCrop = searchParams.get('crop');
        if (paramCrop) {
          setCropType(paramCrop);
        }
      } catch (err) {
        if (active) {
          setError(
            err instanceof Error ? err.message : 'Unable to load harvest prediction.'
          );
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

  const prefillFromFarm = (farm: Farm) => {
    setCropType(farm.current_crop || '');
    setSowingDate(farm.sowing_date || '');
    setIrrigation(farm.irrigation_availability || '');
    setSoilPh(farm.soil_info?.soil_ph != null ? String(farm.soil_info.soil_ph) : '');
    setAvgTemp(
      farm.latest_weather ? String(farm.latest_weather.temperature_c) : ''
    );
  };

  const handleFarmChange = (farmId: string) => {
    setSelectedFarmId(farmId);
    const f = farms.find((item) => item.id === farmId);
    if (f) prefillFromFarm(f);
  };

  const toNum = (v: string): number | null => {
    const t = v.trim();
    if (!t) return null;
    const n = Number(t);
    return Number.isNaN(n) ? null : n;
  };

  const handlePredict = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setPredicting(true);
    try {
      const res = await harvestService.predict({
        farm_id: inputMode === 'farm' && selectedFarmId ? selectedFarmId : null,
        crop_type: cropType.trim() || null,
        sowing_date: sowingDate || null,
        country_area: countryArea.trim() || 'India',
        avg_temp_c: toNum(avgTemp),
        annual_rainfall_mm: toNum(annualRain),
        irrigation_availability: irrigation.trim() || null,
        soil_ph: toNum(soilPh),
      });
      setResult(res);
      setHistory((prev) => [res, ...prev]);
    } catch (err) {
      setError(
        err instanceof ApiRequestError
          ? err.message
          : 'Unable to compute harvest prediction.'
      );
    } finally {
      setPredicting(false);
    }
  };

  return (
    <DashboardLayout>
      <PageTransition>
        <div className="space-y-6">
          {/* Header */}
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-5 border-b border-white/[0.08]">
            <div>
              <p className="text-xs font-mono uppercase tracking-[0.16em] text-zinc-500">
                Module 7 — Regression Yield &amp; Maturity Window
              </p>
              <h1 className="mt-1 font-display text-2xl sm:text-3xl font-bold text-zinc-50">
                Harvest Prediction
              </h1>
            </div>
            {modelInfo && (
              <div className="text-xs font-mono text-zinc-400 bg-white/[0.03] border border-white/10 rounded-xl px-3.5 py-2">
                Active Regressor:{' '}
                <span className="text-emerald-400 font-semibold">
                  {modelInfo.selected_model.model_name}
                </span>{' '}
                (R² {modelInfo.selected_model.r2_score.toFixed(3)})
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
            <Skeleton className="h-80 w-full" />
          ) : (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
              {/* Left Input Form */}
              <GlassCard className="lg:col-span-5 p-6 space-y-5">
                <div className="flex items-center gap-2 p-1 rounded-xl bg-obsidian-950 border border-white/10">
                  <button
                    type="button"
                    onClick={() => setInputMode('farm')}
                    disabled={farms.length === 0}
                    className={`flex-1 rounded-lg py-2 text-xs font-medium transition-colors ${
                      inputMode === 'farm'
                        ? 'bg-zinc-100 text-zinc-950'
                        : 'text-zinc-400 hover:text-zinc-100 disabled:opacity-40'
                    }`}
                  >
                    Use My Farm
                  </button>
                  <button
                    type="button"
                    onClick={() => setInputMode('manual')}
                    className={`flex-1 rounded-lg py-2 text-xs font-medium transition-colors ${
                      inputMode === 'manual'
                        ? 'bg-zinc-100 text-zinc-950'
                        : 'text-zinc-400 hover:text-zinc-100'
                    }`}
                  >
                    Manual Entry
                  </button>
                </div>

                <form onSubmit={handlePredict} className="space-y-4">
                  {inputMode === 'farm' && farms.length > 0 && (
                    <div>
                      <label className="block text-xs text-zinc-400 mb-1.5">
                        Select Farm
                      </label>
                      <select
                        value={selectedFarmId}
                        onChange={(e) => handleFarmChange(e.target.value)}
                        className="sais-input"
                      >
                        {farms.map((f) => (
                          <option key={f.id} value={f.id}>
                            {f.farm_name} ({f.current_crop || 'Crop unset'})
                          </option>
                        ))}
                      </select>
                    </div>
                  )}

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                      <label className="block text-xs text-zinc-400 mb-1">
                        Crop Type *
                      </label>
                      <input
                        required
                        value={cropType}
                        onChange={(e) => setCropType(e.target.value)}
                        placeholder="Wheat, Rice, Maize..."
                        className="sais-input"
                      />
                    </div>
                    <div>
                      <label className="block text-xs text-zinc-400 mb-1">
                        Sowing Date *
                      </label>
                      <input
                        type="date"
                        required
                        value={sowingDate}
                        onChange={(e) => setSowingDate(e.target.value)}
                        className="sais-input"
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                      <label className="block text-xs text-zinc-400 mb-1">
                        Country / Region
                      </label>
                      <input
                        value={countryArea}
                        onChange={(e) => setCountryArea(e.target.value)}
                        placeholder="India"
                        className="sais-input"
                      />
                    </div>
                    <div>
                      <label className="block text-xs text-zinc-400 mb-1">
                        Irrigation
                      </label>
                      <input
                        value={irrigation}
                        onChange={(e) => setIrrigation(e.target.value)}
                        placeholder="Drip, Canal, Rainfed..."
                        className="sais-input"
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-3 gap-2.5">
                    <div>
                      <label className="block text-xs text-zinc-400 mb-1">
                        Temp (°C)
                      </label>
                      <input
                        type="number"
                        step="0.1"
                        value={avgTemp}
                        onChange={(e) => setAvgTemp(e.target.value)}
                        placeholder="24.5"
                        className="sais-input"
                      />
                    </div>
                    <div>
                      <label className="block text-xs text-zinc-400 mb-1">
                        Rain (mm/yr)
                      </label>
                      <input
                        type="number"
                        step="1"
                        value={annualRain}
                        onChange={(e) => setAnnualRain(e.target.value)}
                        placeholder="1100"
                        className="sais-input"
                      />
                    </div>
                    <div>
                      <label className="block text-xs text-zinc-400 mb-1">
                        Soil pH
                      </label>
                      <input
                        type="number"
                        step="0.1"
                        min="0"
                        max="14"
                        value={soilPh}
                        onChange={(e) => setSoilPh(e.target.value)}
                        placeholder="6.8"
                        className="sais-input"
                      />
                    </div>
                  </div>

                  <Button
                    type="submit"
                    variant="primary"
                    size="lg"
                    disabled={predicting}
                    className="w-full"
                  >
                    {predicting ? (
                      <>
                        <Loader2 className="h-4 w-4 animate-spin" />
                        Estimating Harvest...
                      </>
                    ) : (
                      <>
                        <Sparkles className="h-4 w-4" />
                        Predict Harvest &amp; Yield
                      </>
                    )}
                  </Button>
                </form>
              </GlassCard>

              {/* Right Prediction Results */}
              <div className="lg:col-span-7 space-y-5">
                {result ? (
                  <>
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                      <GlassCard className="p-5">
                        <p className="text-xs text-zinc-400">Estimated Harvest Date</p>
                        <p className="mt-2 font-mono text-2xl font-bold text-emerald-400">
                          {result.estimated_harvest_date}
                        </p>
                        {result.uncertainty_range?.harvest_earliest && (
                          <p className="mt-1 text-[11px] text-zinc-500">
                            Window: {result.uncertainty_range.harvest_earliest} to{' '}
                            {result.uncertainty_range.harvest_latest}
                          </p>
                        )}
                      </GlassCard>

                      <GlassCard className="p-5">
                        <p className="text-xs text-zinc-400">Expected Crop Duration</p>
                        <p className="mt-2 font-mono text-2xl font-bold text-zinc-50">
                          {result.expected_duration_days} days
                        </p>
                        <p className="mt-1 text-[11px] text-zinc-500">
                          Sown: {result.sowing_date}
                        </p>
                      </GlassCard>

                      <GlassCard className="p-5">
                        <p className="text-xs text-zinc-400 flex items-center gap-1.5">
                          <Scale className="h-3.5 w-3.5" />
                          Predicted Yield
                        </p>
                        <p className="mt-2 font-mono text-2xl font-bold text-zinc-50">
                          {result.predicted_yield !== null
                            ? `${result.predicted_yield} kg/ha`
                            : 'N/A'}
                        </p>
                        {result.uncertainty_range?.rmse_margin != null ? (
                          <p className="mt-1 text-[11px] text-zinc-500">
                            &plusmn;{result.uncertainty_range.rmse_margin} kg/ha (
                            {result.uncertainty_range.yield_low}–
                            {result.uncertainty_range.yield_high})
                          </p>
                        ) : (
                          <p className="mt-1 text-[11px] text-zinc-500">
                            Outside FAO 10-crop yield set
                          </p>
                        )}
                      </GlassCard>
                    </div>

                    <GlassCard className="p-5 space-y-3">
                      <div className="flex items-start gap-2.5 text-xs text-zinc-300 leading-relaxed">
                        <Info className="h-4 w-4 text-zinc-400 shrink-0 mt-0.5" />
                        <span>{result.yield_note}</span>
                      </div>
                    </GlassCard>

                    <GlassCard className="p-6 space-y-3">
                      <h3 className="font-display text-base font-semibold text-zinc-100">
                        Factors Influencing This Estimate
                      </h3>
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                        {result.influencing_factors.map((f) => (
                          <div
                            key={f.factor}
                            className="rounded-xl bg-obsidian-950/70 border border-white/[0.08] p-3.5 space-y-1"
                          >
                            <p className="text-xs font-semibold text-zinc-200">{f.factor}</p>
                            <p className="text-xs text-zinc-400 leading-relaxed">{f.detail}</p>
                          </div>
                        ))}
                      </div>
                    </GlassCard>
                  </>
                ) : (
                  <GlassCard className="p-10 text-center space-y-3">
                    <CalendarClock className="h-8 w-8 text-zinc-500 mx-auto" />
                    <h2 className="font-display text-lg font-semibold text-zinc-100">
                      Estimate harvest date &amp; yield
                    </h2>
                    <p className="text-xs text-zinc-400 max-w-md mx-auto leading-relaxed">
                      Select a farm or enter your crop type and sowing date to estimate the
                      harvest window, duration, and ML yield prediction with uncertainty bounds.
                    </p>
                  </GlassCard>
                )}
              </div>
            </div>
          )}

          {/* Regression Model Evaluation Table */}
          {modelInfo && (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
              <GlassCard className="lg:col-span-7 p-6 space-y-4">
                <h3 className="font-display text-base font-semibold text-zinc-100 flex items-center gap-2">
                  <BarChart3 className="h-4 w-4 text-emerald-400" />
                  Held-Out Test Evaluation ({modelInfo.dataset.test_rows} samples)
                </h3>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead>
                      <tr className="border-b border-white/[0.08] text-zinc-400 font-mono">
                        <th className="py-2 pr-4">Regressor</th>
                        <th className="py-2 pr-4">MAE (kg/ha)</th>
                        <th className="py-2 pr-4">RMSE (kg/ha)</th>
                        <th className="py-2">R² Score</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-white/[0.06]">
                      {modelInfo.model_comparisons.map((row) => {
                        const selected =
                          row.model_name === modelInfo.selected_model.model_name;
                        return (
                          <tr key={row.model_name}>
                            <td className="py-2.5 pr-4 font-medium text-zinc-100 flex items-center gap-2">
                              {row.model_name}
                              {selected && (
                                <span className="inline-flex items-center gap-1 rounded-md bg-emerald-500/15 px-2 py-0.5 text-[10px] font-mono text-emerald-300 border border-emerald-500/30">
                                  <CheckCircle2 className="h-3 w-3" /> Selected
                                </span>
                              )}
                            </td>
                            <td className="py-2.5 pr-4 font-mono text-zinc-200">
                              {row.mae_kg_per_ha}
                            </td>
                            <td className="py-2.5 pr-4 font-mono text-zinc-200">
                              {row.rmse_kg_per_ha}
                            </td>
                            <td className="py-2.5 font-mono text-zinc-200">
                              {row.r2_score}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </GlassCard>

              <GlassCard className="lg:col-span-5 p-6 space-y-3">
                <h3 className="font-display text-base font-semibold text-zinc-100 flex items-center gap-2">
                  <Info className="h-4 w-4 text-zinc-400" />
                  Dataset Scope &amp; Limitations
                </h3>
                <p className="text-xs text-zinc-400">
                  Trained on{' '}
                  <span className="font-mono text-zinc-200">{modelInfo.dataset.total_rows}</span>{' '}
                  FAO historical rows ({modelInfo.dataset.year_range[0]}–
                  {modelInfo.dataset.year_range[1]}) across{' '}
                  <span className="font-mono text-zinc-200">
                    {modelInfo.dataset.num_countries}
                  </span>{' '}
                  countries.
                </p>
                <ul className="space-y-2 text-xs text-zinc-400 leading-relaxed">
                  {modelInfo.dataset_limitations.map((lim) => (
                    <li key={lim} className="flex items-start gap-2">
                      <span className="text-zinc-600 mt-1">&bull;</span>
                      <span>{lim}</span>
                    </li>
                  ))}
                </ul>
              </GlassCard>
            </div>
          )}

          {history.length > 0 && (
            <GlassCard className="p-6 space-y-3">
              <h3 className="font-display text-base font-semibold text-zinc-100">
                Recent Harvest Predictions
              </h3>
              <div className="space-y-2">
                {history.slice(0, 6).map((item) => (
                  <div
                    key={item.id}
                    className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 rounded-xl bg-white/[0.02] border border-white/[0.06] px-4 py-3 text-xs"
                  >
                    <div>
                      <span className="font-semibold text-zinc-100">{item.crop_name}</span>{' '}
                      <span className="text-zinc-400">
                        &bull; Harvest: {item.estimated_harvest_date} ({item.expected_duration_days}{' '}
                        days)
                      </span>
                    </div>
                    <div className="font-mono text-zinc-400">
                      {item.predicted_yield !== null
                        ? `${item.predicted_yield} kg/ha`
                        : 'Window only'}{' '}
                      &bull; {new Date(item.created_at).toLocaleString()}
                    </div>
                  </div>
                ))}
              </div>
            </GlassCard>
          )}
        </div>
      </PageTransition>
    </DashboardLayout>
  );
};
