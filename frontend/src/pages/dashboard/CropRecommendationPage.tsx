import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  Sprout,
  Sparkles,
  AlertCircle,
  AlertTriangle,
  Loader2,
  BarChart3,
  Info,
  CheckCircle2,
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Cell,
  ReferenceLine,
} from 'recharts';
import { DashboardLayout } from '@/components/layout/DashboardLayout';
import { GlassCard } from '@/components/ui/GlassCard';
import { Button } from '@/components/ui/Button';
import { Skeleton } from '@/components/ui/Skeleton';
import { PageTransition } from '@/components/ui/PageTransition';
import { farmService } from '@/services/farmService';
import { cropRecommendationService } from '@/services/cropRecommendationService';
import { ApiRequestError } from '@/services/api';
import type { Farm } from '@/types/farm';
import type {
  CropModelInfo,
  CropPredictionResult,
} from '@/types/cropRecommendation';

export const CropRecommendationPage: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [farms, setFarms] = useState<Farm[]>([]);
  const [selectedFarmId, setSelectedFarmId] = useState<string>('');
  const [inputMode, setInputMode] = useState<'farm' | 'manual'>('manual');

  const [nitrogen, setNitrogen] = useState('');
  const [phosphorus, setPhosphorus] = useState('');
  const [potassium, setPotassium] = useState('');
  const [temperature, setTemperature] = useState('');
  const [humidity, setHumidity] = useState('');
  const [soilPh, setSoilPh] = useState('');
  const [rainfall, setRainfall] = useState('');

  const [prediction, setPrediction] = useState<CropPredictionResult | null>(null);
  const [modelInfo, setModelInfo] = useState<CropModelInfo | null>(null);
  const [history, setHistory] = useState<CropPredictionResult[]>([]);
  const [loadingInit, setLoadingInit] = useState(true);
  const [predicting, setPredicting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    const loadAll = async () => {
      setLoadingInit(true);
      try {
        const [farmList, info, hist] = await Promise.all([
          farmService.listFarms(),
          cropRecommendationService.getModelInfo(),
          cropRecommendationService.getHistory(),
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
      } catch (err) {
        if (active) {
          setError(
            err instanceof Error ? err.message : 'Unable to load crop recommendation engine.'
          );
        }
      } finally {
        if (active) setLoadingInit(false);
      }
    };
    void loadAll();
    return () => {
      active = false;
    };
  }, []);

  const prefillFromFarm = (farm: Farm) => {
    setNitrogen(farm.soil_info?.nitrogen != null ? String(farm.soil_info.nitrogen) : '');
    setPhosphorus(
      farm.soil_info?.phosphorus != null ? String(farm.soil_info.phosphorus) : ''
    );
    setPotassium(farm.soil_info?.potassium != null ? String(farm.soil_info.potassium) : '');
    setSoilPh(farm.soil_info?.soil_ph != null ? String(farm.soil_info.soil_ph) : '');
    setTemperature(
      farm.latest_weather ? String(farm.latest_weather.temperature_c) : ''
    );
    setHumidity(farm.latest_weather ? String(farm.latest_weather.humidity_pct) : '');
    setRainfall(farm.latest_weather ? String(farm.latest_weather.rainfall_mm) : '');
  };

  const handleFarmChange = (farmId: string) => {
    setSelectedFarmId(farmId);
    const found = farms.find((f) => f.id === farmId);
    if (found) prefillFromFarm(found);
  };

  const toNum = (val: string): number | null => {
    const t = val.trim();
    if (!t) return null;
    const n = Number(t);
    return Number.isNaN(n) ? null : n;
  };

  const handlePredict = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setPredicting(true);

    try {
      const result = await cropRecommendationService.predict({
        farm_id: inputMode === 'farm' && selectedFarmId ? selectedFarmId : null,
        nitrogen: toNum(nitrogen),
        phosphorus: toNum(phosphorus),
        potassium: toNum(potassium),
        temperature: toNum(temperature),
        humidity: toNum(humidity),
        soil_ph: toNum(soilPh),
        rainfall: toNum(rainfall),
      });
      setPrediction(result);
      setHistory((prev) => [result, ...prev]);
    } catch (err) {
      setError(
        err instanceof ApiRequestError
          ? err.message
          : 'Prediction failed. Verify all 7 inputs are numeric.'
      );
    } finally {
      setPredicting(false);
    }
  };

  return (
    <DashboardLayout>
      <PageTransition>
        <div className="space-y-7">
          {/* Header */}
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-5 border-b border-white/[0.08]">
            <div>
              <p className="text-xs font-mono uppercase tracking-[0.16em] text-zinc-500">
                Module 2 — Supervised Classification &amp; SHAP
              </p>
              <h1 className="mt-1 font-display text-2xl sm:text-3xl font-bold text-zinc-50">
                AI Crop Recommendation
              </h1>
            </div>
            {modelInfo && (
              <div className="text-xs font-mono text-zinc-400 bg-white/[0.03] border border-white/10 rounded-xl px-3.5 py-2">
                Active Model:{' '}
                <span className="text-emerald-400 font-semibold">
                  {modelInfo.selected_model.model_name}
                </span>{' '}
                (Acc {(modelInfo.selected_model.test_accuracy * 100).toFixed(2)}%)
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
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
              <Skeleton className="h-96 lg:col-span-5" />
              <Skeleton className="h-96 lg:col-span-7" />
            </div>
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
                        Select Farm (auto-fills soil &amp; weather)
                      </label>
                      <select
                        value={selectedFarmId}
                        onChange={(e) => handleFarmChange(e.target.value)}
                        className="sais-input"
                      >
                        {farms.map((f) => (
                          <option key={f.id} value={f.id}>
                            {f.farm_name} ({f.district}, {f.state})
                          </option>
                        ))}
                      </select>
                    </div>
                  )}

                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="block text-xs text-zinc-400 mb-1">
                        Nitrogen (N)
                      </label>
                      <input
                        type="number"
                        step="0.1"
                        min="0"
                        required
                        value={nitrogen}
                        onChange={(e) => setNitrogen(e.target.value)}
                        placeholder="e.g., 90"
                        className="sais-input"
                      />
                    </div>
                    <div>
                      <label className="block text-xs text-zinc-400 mb-1">
                        Phosphorus (P)
                      </label>
                      <input
                        type="number"
                        step="0.1"
                        min="0"
                        required
                        value={phosphorus}
                        onChange={(e) => setPhosphorus(e.target.value)}
                        placeholder="e.g., 42"
                        className="sais-input"
                      />
                    </div>
                    <div>
                      <label className="block text-xs text-zinc-400 mb-1">
                        Potassium (K)
                      </label>
                      <input
                        type="number"
                        step="0.1"
                        min="0"
                        required
                        value={potassium}
                        onChange={(e) => setPotassium(e.target.value)}
                        placeholder="e.g., 43"
                        className="sais-input"
                      />
                    </div>
                    <div>
                      <label className="block text-xs text-zinc-400 mb-1">Soil pH</label>
                      <input
                        type="number"
                        step="0.1"
                        min="0"
                        max="14"
                        required
                        value={soilPh}
                        onChange={(e) => setSoilPh(e.target.value)}
                        placeholder="e.g., 6.5"
                        className="sais-input"
                      />
                    </div>
                    <div>
                      <label className="block text-xs text-zinc-400 mb-1">
                        Temperature (°C)
                      </label>
                      <input
                        type="number"
                        step="0.1"
                        required
                        value={temperature}
                        onChange={(e) => setTemperature(e.target.value)}
                        placeholder="e.g., 24.5"
                        className="sais-input"
                      />
                    </div>
                    <div>
                      <label className="block text-xs text-zinc-400 mb-1">
                        Humidity (%)
                      </label>
                      <input
                        type="number"
                        step="0.1"
                        min="0"
                        max="100"
                        required
                        value={humidity}
                        onChange={(e) => setHumidity(e.target.value)}
                        placeholder="e.g., 80"
                        className="sais-input"
                      />
                    </div>
                    <div className="col-span-2">
                      <label className="block text-xs text-zinc-400 mb-1">
                        Rainfall (mm)
                      </label>
                      <input
                        type="number"
                        step="0.1"
                        min="0"
                        required
                        value={rainfall}
                        onChange={(e) => setRainfall(e.target.value)}
                        placeholder="e.g., 200"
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
                        Running ML &amp; SHAP...
                      </>
                    ) : (
                      <>
                        <Sparkles className="h-4 w-4" />
                        Recommend Optimal Crop
                      </>
                    )}
                  </Button>
                </form>
              </GlassCard>

              {/* Right Prediction Output + SHAP */}
              <div className="lg:col-span-7 space-y-5">
                {prediction ? (
                  <>
                    <GlassCard className="p-6 space-y-4 border border-white/15">
                      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                        <div>
                          <p className="text-xs font-mono uppercase tracking-wider text-zinc-400">
                            Best Recommended Crop
                          </p>
                          <h2 className="mt-1 font-display text-3xl font-bold capitalize text-zinc-50 flex items-center gap-2.5">
                            <Sprout className="h-7 w-7 text-emerald-400" />
                            {prediction.recommended_crop}
                          </h2>
                        </div>
                        <div className="text-left sm:text-right">
                          <p className="text-xs text-zinc-400">Model Confidence</p>
                          <p className="font-mono text-2xl font-bold text-emerald-400">
                            {(prediction.confidence * 100).toFixed(1)}%
                          </p>
                        </div>
                      </div>

                      {prediction.out_of_range_warnings.length > 0 && (
                        <div className="rounded-xl bg-amber-500/10 border border-amber-500/25 p-3.5 space-y-1 text-xs text-amber-200">
                          <p className="font-semibold flex items-center gap-1.5">
                            <AlertTriangle className="h-4 w-4 text-amber-400" />
                            Out-of-distribution input notice
                          </p>
                          {prediction.out_of_range_warnings.map((w) => (
                            <p key={w} className="text-amber-200/90">
                              &bull; {w}
                            </p>
                          ))}
                        </div>
                      )}

                      <div className="pt-2 border-t border-white/[0.08] flex flex-wrap gap-2">
                        <Button
                          type="button"
                          variant="secondary"
                          size="sm"
                          onClick={() =>
                            navigate(
                              `/market?crop=${encodeURIComponent(prediction.recommended_crop)}`
                            )
                          }
                        >
                          Check Market Prices
                        </Button>
                        <Button
                          type="button"
                          variant="secondary"
                          size="sm"
                          onClick={() => {
                            const params = new URLSearchParams({
                              crop: prediction.recommended_crop,
                            });
                            if (inputMode === 'farm' && selectedFarmId) {
                              params.set('farmId', selectedFarmId);
                            }
                            navigate(`/harvest?${params.toString()}`);
                          }}
                        >
                          Predict Harvest
                        </Button>
                      </div>
                    </GlassCard>

                    {/* Alternative Crops Probability Chart */}
                    <GlassCard className="p-6 space-y-3">
                      <h3 className="font-display text-base font-semibold text-zinc-100">
                        Top-5 Crop Probabilities
                      </h3>
                      <div className="h-52 w-full">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart
                            data={prediction.alternatives.map((a) => ({
                              crop: a.crop,
                              pct: Number((a.probability * 100).toFixed(1)),
                            }))}
                            layout="vertical"
                            margin={{ left: 20, right: 20 }}
                          >
                            <CartesianGrid stroke="rgba(255,255,255,0.06)" horizontal={false} />
                            <XAxis type="number" domain={[0, 100]} stroke="#71717A" fontSize={11} />
                            <YAxis
                              type="category"
                              dataKey="crop"
                              stroke="#D4D4D8"
                              fontSize={12}
                              width={95}
                            />
                            <Tooltip
                              contentStyle={{
                                backgroundColor: '#101114',
                                borderColor: 'rgba(255,255,255,0.12)',
                                borderRadius: '10px',
                                fontSize: '12px',
                              }}
                            />
                            <Bar dataKey="pct" name="Probability (%)" radius={[0, 6, 6, 0]}>
                              {prediction.alternatives.map((entry, idx) => (
                                <Cell
                                  key={entry.crop}
                                  fill={idx === 0 ? '#10B981' : '#52525B'}
                                />
                              ))}
                            </Bar>
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    </GlassCard>

                    {/* SHAP Feature Explanation */}
                    <GlassCard className="p-6 space-y-3">
                      <div className="flex items-center justify-between">
                        <h3 className="font-display text-base font-semibold text-zinc-100">
                          SHAP Feature Attribution ({prediction.recommended_crop})
                        </h3>
                        <span className="text-[11px] font-mono text-zinc-500">
                          Log-odds / probability impact
                        </span>
                      </div>
                      <p className="text-xs text-zinc-400">
                        Positive bars increased confidence for{' '}
                        <strong className="text-zinc-200 capitalize">
                          {prediction.recommended_crop}
                        </strong>
                        ; negative bars pushed against it.
                      </p>
                      <div className="h-60 w-full">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart
                            data={prediction.shap_explanation}
                            layout="vertical"
                            margin={{ left: 30, right: 20 }}
                          >
                            <CartesianGrid stroke="rgba(255,255,255,0.06)" horizontal={false} />
                            <XAxis type="number" stroke="#71717A" fontSize={11} />
                            <YAxis
                              type="category"
                              dataKey="display_name"
                              stroke="#D4D4D8"
                              fontSize={11}
                              width={120}
                            />
                            <ReferenceLine x={0} stroke="#52525B" />
                            <Tooltip
                              contentStyle={{
                                backgroundColor: '#101114',
                                borderColor: 'rgba(255,255,255,0.12)',
                                borderRadius: '10px',
                                fontSize: '12px',
                              }}
                            />
                            <Bar dataKey="shap_value" name="SHAP Impact" radius={4}>
                              {prediction.shap_explanation.map((item) => (
                                <Cell
                                  key={item.feature}
                                  fill={item.shap_value >= 0 ? '#34D399' : '#A1A1AA'}
                                />
                              ))}
                            </Bar>
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    </GlassCard>
                  </>
                ) : (
                  <GlassCard className="p-10 text-center space-y-3">
                    <Sprout className="h-8 w-8 text-zinc-500 mx-auto" />
                    <h2 className="font-display text-lg font-semibold text-zinc-100">
                      Ready to recommend crops
                    </h2>
                    <p className="text-xs text-zinc-400 max-w-md mx-auto leading-relaxed">
                      Select an existing farm or enter soil NPK, pH, temperature, humidity, and
                      rainfall on the left to generate ranked crop probabilities and SHAP
                      explanations.
                    </p>
                  </GlassCard>
                )}
              </div>
            </div>
          )}

          {/* Authentic Model Evaluation Comparison & Dataset Limitations */}
          {modelInfo && (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
              <GlassCard className="lg:col-span-7 p-6 space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="font-display text-base font-semibold text-zinc-100 flex items-center gap-2">
                    <BarChart3 className="h-4 w-4 text-emerald-400" />
                    Held-Out Test Set Model Comparison ({modelInfo.dataset.test_rows} samples)
                  </h3>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead>
                      <tr className="border-b border-white/[0.08] text-zinc-400 font-mono">
                        <th className="py-2.5 pr-4">Model</th>
                        <th className="py-2.5 pr-4">Accuracy</th>
                        <th className="py-2.5 pr-4">Precision</th>
                        <th className="py-2.5 pr-4">Recall</th>
                        <th className="py-2.5">F1 (Macro)</th>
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
                              {(row.accuracy * 100).toFixed(2)}%
                            </td>
                            <td className="py-2.5 pr-4 font-mono text-zinc-200">
                              {(row.precision_macro * 100).toFixed(2)}%
                            </td>
                            <td className="py-2.5 pr-4 font-mono text-zinc-200">
                              {(row.recall_macro * 100).toFixed(2)}%
                            </td>
                            <td className="py-2.5 font-mono text-zinc-200">
                              {(row.f1_macro * 100).toFixed(2)}%
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
                <p className="text-[11px] text-zinc-500 leading-relaxed">
                  5-fold CV F1-macro comparison: 7 core features ={' '}
                  <span className="font-mono text-zinc-300">
                    {(
                      modelInfo.feature_engineering_experiment
                        .base_7_features_rf_f1_macro * 100
                    ).toFixed(2)}
                    %
                  </span>{' '}
                  vs. 11 engineered features ={' '}
                  <span className="font-mono text-zinc-300">
                    {(
                      modelInfo.feature_engineering_experiment
                        .engineered_11_features_rf_f1_macro * 100
                    ).toFixed(2)}
                    %
                  </span>
                  . {modelInfo.feature_engineering_experiment.note}
                </p>
              </GlassCard>

              <GlassCard className="lg:col-span-5 p-6 space-y-3">
                <h3 className="font-display text-base font-semibold text-zinc-100 flex items-center gap-2">
                  <Info className="h-4 w-4 text-zinc-400" />
                  Dataset Scope &amp; Limitations
                </h3>
                <p className="text-xs text-zinc-400">
                  Trained on <span className="font-mono text-zinc-200">{modelInfo.dataset.total_rows}</span>{' '}
                  records across{' '}
                  <span className="font-mono text-zinc-200">{modelInfo.dataset.num_classes}</span>{' '}
                  crop classes (missing values: 0).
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

          {/* Recent Saved History */}
          {history.length > 0 && (
            <GlassCard className="p-6 space-y-3">
              <h3 className="font-display text-base font-semibold text-zinc-100">
                Recent Crop Recommendations
              </h3>
              <div className="space-y-2">
                {history.slice(0, 6).map((item) => (
                  <div
                    key={item.id}
                    className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 rounded-xl bg-white/[0.02] border border-white/[0.06] px-4 py-3 text-xs"
                  >
                    <div>
                      <span className="font-semibold capitalize text-zinc-100">
                        {item.recommended_crop}
                      </span>{' '}
                      <span className="text-zinc-500">
                        (N:{item.input_features.N}, P:{item.input_features.P}, K:
                        {item.input_features.K}, pH:{item.input_features.ph})
                      </span>
                    </div>
                    <div className="font-mono text-zinc-400">
                      {(item.confidence * 100).toFixed(1)}% &bull;{' '}
                      {new Date(item.created_at).toLocaleString()}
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
