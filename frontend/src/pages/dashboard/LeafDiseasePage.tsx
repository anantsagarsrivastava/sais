import React, { useEffect, useRef, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  ScanSearch,
  UploadCloud,
  AlertCircle,
  AlertTriangle,
  CheckCircle2,
  Info,
  BookOpen,
  Cpu,
  Image as ImageIcon,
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
} from 'recharts';
import { DashboardLayout } from '@/components/layout/DashboardLayout';
import { GlassCard } from '@/components/ui/GlassCard';
import { Button } from '@/components/ui/Button';
import { Skeleton } from '@/components/ui/Skeleton';
import { PageTransition } from '@/components/ui/PageTransition';
import { farmService } from '@/services/farmService';
import { leafDiseaseService } from '@/services/leafDiseaseService';
import { ApiRequestError } from '@/services/api';
import type { Farm } from '@/types/farm';
import type {
  DiseaseModelInfo,
  DiseasePredictionResult,
  KnowledgeBaseResponse,
} from '@/types/leafDisease';

export const LeafDiseasePage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const [farms, setFarms] = useState<Farm[]>([]);
  const [selectedFarmId, setSelectedFarmId] = useState('');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);

  const [prediction, setPrediction] = useState<DiseasePredictionResult | null>(null);
  const [modelInfo, setModelInfo] = useState<DiseaseModelInfo | null>(null);
  const [knowledgeBase, setKnowledgeBase] = useState<KnowledgeBaseResponse | null>(null);
  const [history, setHistory] = useState<DiseasePredictionResult[]>([]);
  const [showKb, setShowKb] = useState(false);

  const [loadingInit, setLoadingInit] = useState(true);
  const [scanning, setScanning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    const init = async () => {
      setLoadingInit(true);
      try {
        const [farmList, info, kb, hist] = await Promise.all([
          farmService.listFarms(),
          leafDiseaseService.getModelInfo(),
          leafDiseaseService.getKnowledgeBase(),
          leafDiseaseService.getHistory(),
        ]);
        if (!active) return;
        setFarms(farmList);
        setModelInfo(info);
        setKnowledgeBase(kb);
        setHistory(hist);
        if (farmList.length > 0) {
          const paramFarmId = searchParams.get('farmId');
          const initialFarm =
            (paramFarmId && farmList.find((f) => f.id === paramFarmId)) || farmList[0];
          setSelectedFarmId(initialFarm.id);
        }
      } catch (err) {
        if (active) {
          setError(
            err instanceof Error ? err.message : 'Unable to load leaf disease module.'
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

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const handleSelectFile = (file: File | null) => {
    setError(null);
    if (!file) return;
    const validTypes = ['image/jpeg', 'image/png', 'image/webp'];
    const ext = file.name.toLowerCase();
    if (
      !validTypes.includes(file.type) &&
      !ext.endsWith('.jpg') &&
      !ext.endsWith('.jpeg') &&
      !ext.endsWith('.png') &&
      !ext.endsWith('.webp')
    ) {
      setError('Unsupported file type. Please upload a JPG, PNG, or WEBP leaf photo.');
      return;
    }
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
    setPrediction(null);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files?.[0] || null;
    handleSelectFile(file);
  };

  const handleScan = async () => {
    if (!selectedFile) {
      setError('Please select or drop a leaf image first.');
      return;
    }
    setScanning(true);
    setError(null);
    try {
      const res = await leafDiseaseService.predict(
        selectedFile,
        selectedFarmId || null
      );
      setPrediction(res);
      setHistory((prev) => [res, ...prev]);
    } catch (err) {
      setError(
        err instanceof ApiRequestError
          ? err.message
          : 'Leaf screening failed. Check image format and try again.'
      );
    } finally {
      setScanning(false);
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
                Extra Feature — PyTorch Transfer Learning Vision
              </p>
              <h1 className="mt-1 font-display text-2xl sm:text-3xl font-bold text-zinc-50">
                AI Leaf Disease Detection
              </h1>
            </div>

            <div className="flex flex-wrap items-center gap-2.5">
              {modelInfo && (
                <span className="text-xs font-mono text-zinc-400 bg-white/[0.03] border border-white/10 rounded-xl px-3 py-2">
                  MobileNetV3 Val Acc:{' '}
                  <span className="text-emerald-400 font-semibold">
                    {(modelInfo.metrics.val_accuracy * 100).toFixed(1)}%
                  </span>
                </span>
              )}
              <Button
                variant="secondary"
                size="sm"
                onClick={() => setShowKb((prev) => !prev)}
              >
                <BookOpen className="h-3.5 w-3.5" />
                {showKb ? 'Hide Knowledge Base' : 'Disease Knowledge Base'}
              </Button>
            </div>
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
              {/* Left Upload & Scan Panel */}
              <GlassCard className="lg:col-span-5 p-6 space-y-5">
                {farms.length > 0 && (
                  <div>
                    <label className="block text-xs text-zinc-400 mb-1.5">
                      Link Scan to Farm (Optional)
                    </label>
                    <select
                      value={selectedFarmId}
                      onChange={(e) => setSelectedFarmId(e.target.value)}
                      className="sais-input"
                    >
                      <option value="">No specific farm</option>
                      {farms.map((f) => (
                        <option key={f.id} value={f.id}>
                          {f.farm_name} ({f.current_crop || f.district})
                        </option>
                      ))}
                    </select>
                  </div>
                )}

                {/* Drag-and-Drop Zone */}
                <div
                  onDragOver={(e) => {
                    e.preventDefault();
                    setDragging(true);
                  }}
                  onDragLeave={() => setDragging(false)}
                  onDrop={handleDrop}
                  onClick={() => !scanning && fileInputRef.current?.click()}
                  className={`relative rounded-2xl border-2 border-dashed p-6 text-center cursor-pointer transition-colors overflow-hidden ${
                    dragging
                      ? 'border-emerald-400 bg-emerald-500/10'
                      : 'border-white/15 bg-obsidian-950/60 hover:border-white/30'
                  }`}
                >
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept="image/jpeg,image/png,image/webp"
                    className="hidden"
                    onChange={(e) => handleSelectFile(e.target.files?.[0] || null)}
                  />

                  {previewUrl ? (
                    <div className="relative rounded-xl overflow-hidden border border-white/10">
                      <img
                        src={previewUrl}
                        alt="Uploaded leaf preview"
                        className="w-full h-64 object-cover"
                      />
                      {/* Animated Scanning Laser Bar */}
                      {scanning && (
                        <div className="absolute inset-0 bg-black/55 backdrop-blur-[1px] flex flex-col items-center justify-center">
                          <motion.div
                            animate={{ y: [-110, 110, -110] }}
                            transition={{
                              duration: 1.8,
                              repeat: Infinity,
                              ease: 'easeInOut',
                            }}
                            className="absolute left-0 right-0 h-1 bg-gradient-to-r from-transparent via-emerald-400 to-transparent shadow-[0_0_20px_#34D399]"
                          />
                          <p className="relative z-10 rounded-full bg-obsidian-950/90 border border-emerald-400/30 px-4 py-1.5 text-xs font-mono text-emerald-300">
                            Preprocessing &amp; running PyTorch CNN...
                          </p>
                        </div>
                      )}
                    </div>
                  ) : (
                    <div className="py-10 space-y-3">
                      <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl bg-white/[0.04] border border-white/10 text-zinc-300">
                        <UploadCloud className="h-5 w-5" />
                      </div>
                      <div className="space-y-1">
                        <p className="text-sm font-medium text-zinc-100">
                          Drag &amp; drop a leaf image here
                        </p>
                        <p className="text-xs text-zinc-500">
                          or click to browse (JPG, PNG, WEBP up to 10 MB)
                        </p>
                      </div>
                    </div>
                  )}
                </div>

                <div className="flex gap-2.5">
                  <Button
                    type="button"
                    variant="secondary"
                    size="sm"
                    disabled={scanning}
                    onClick={() => fileInputRef.current?.click()}
                    className="flex-1"
                  >
                    <ImageIcon className="h-4 w-4" />
                    Choose Photo
                  </Button>
                  <Button
                    type="button"
                    variant="primary"
                    size="sm"
                    disabled={!selectedFile || scanning}
                    onClick={handleScan}
                    className="flex-1"
                  >
                    <ScanSearch className="h-4 w-4" />
                    {scanning ? 'Scanning...' : 'Analyze Leaf'}
                  </Button>
                </div>
              </GlassCard>

              {/* Right Result & Advisory Panel */}
              <div className="lg:col-span-7 space-y-5">
                {prediction ? (
                  <>
                    <GlassCard className="p-6 space-y-4 border border-white/15">
                      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                        <div>
                          <p className="text-xs font-mono uppercase tracking-wider text-zinc-400">
                            Predicted Classification
                          </p>
                          <h2 className="mt-1 font-display text-2xl font-bold text-zinc-50 flex items-center gap-2">
                            {prediction.advisory.is_healthy ? (
                              <CheckCircle2 className="h-6 w-6 text-emerald-400" />
                            ) : (
                              <AlertTriangle className="h-6 w-6 text-amber-400" />
                            )}
                            {prediction.display_name}
                          </h2>
                          <p className="text-xs text-zinc-400 mt-1">
                            Pathogen / Status: {prediction.advisory.pathogen_type}
                          </p>
                        </div>
                        <div className="text-left sm:text-right">
                          <p className="text-xs text-zinc-400">Confidence</p>
                          <p
                            className={`font-mono text-2xl font-bold ${
                              prediction.low_confidence_warning
                                ? 'text-amber-300'
                                : 'text-emerald-400'
                            }`}
                          >
                            {(prediction.confidence * 100).toFixed(1)}%
                          </p>
                        </div>
                      </div>

                      {prediction.low_confidence_warning && (
                        <div className="rounded-xl bg-amber-500/10 border border-amber-500/30 p-3.5 text-xs text-amber-200 flex items-start gap-2.5">
                          <AlertTriangle className="h-4 w-4 text-amber-400 shrink-0 mt-0.5" />
                          <span>
                            <strong>Low-Confidence Warning:</strong> Confidence is below 70%.
                            Lighting, leaf angle, or an untrained crop species may reduce
                            reliability. Capture a clearer close-up or verify with an agronomist.
                          </span>
                        </div>
                      )}

                      <div className="rounded-xl bg-obsidian-950/70 border border-white/[0.08] p-3.5 text-xs text-zinc-400 flex items-start gap-2.5">
                        <Info className="h-4 w-4 text-zinc-400 shrink-0 mt-0.5" />
                        <span>{prediction.advisory.disclaimer}</span>
                      </div>
                    </GlassCard>

                    {/* Top Class Probabilities */}
                    <GlassCard className="p-6 space-y-3">
                      <h3 className="font-display text-base font-semibold text-zinc-100">
                        Top Class Probabilities
                      </h3>
                      <div className="h-48 w-full">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart
                            data={prediction.top_predictions.map((p) => ({
                              name: p.display_name,
                              pct: Number((p.confidence * 100).toFixed(1)),
                            }))}
                            layout="vertical"
                            margin={{ left: 30, right: 20 }}
                          >
                            <CartesianGrid stroke="rgba(255,255,255,0.06)" horizontal={false} />
                            <XAxis type="number" domain={[0, 100]} stroke="#71717A" fontSize={11} />
                            <YAxis
                              type="category"
                              dataKey="name"
                              stroke="#D4D4D8"
                              fontSize={11}
                              width={155}
                            />
                            <Tooltip
                              contentStyle={{
                                backgroundColor: '#101114',
                                borderColor: 'rgba(255,255,255,0.12)',
                                borderRadius: '10px',
                                fontSize: '12px',
                              }}
                            />
                            <Bar dataKey="pct" name="Confidence (%)" radius={[0, 6, 6, 0]}>
                              {prediction.top_predictions.map((entry, idx) => (
                                <Cell
                                  key={entry.label}
                                  fill={idx === 0 ? '#10B981' : '#52525B'}
                                />
                              ))}
                            </Bar>
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    </GlassCard>

                    {/* Advisory Details */}
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <GlassCard className="p-5 space-y-2">
                        <h4 className="font-display text-sm font-semibold text-zinc-100">
                          Symptoms
                        </h4>
                        <ul className="space-y-1.5 text-xs text-zinc-400">
                          {prediction.advisory.symptoms.map((s) => (
                            <li key={s}>&bull; {s}</li>
                          ))}
                        </ul>
                      </GlassCard>
                      <GlassCard className="p-5 space-y-2">
                        <h4 className="font-display text-sm font-semibold text-zinc-100">
                          Possible Causes
                        </h4>
                        <ul className="space-y-1.5 text-xs text-zinc-400">
                          {prediction.advisory.possible_causes.map((c) => (
                            <li key={c}>&bull; {c}</li>
                          ))}
                        </ul>
                      </GlassCard>
                      <GlassCard className="p-5 space-y-2">
                        <h4 className="font-display text-sm font-semibold text-zinc-100">
                          Prevention Methods
                        </h4>
                        <ul className="space-y-1.5 text-xs text-zinc-400">
                          {prediction.advisory.prevention_methods.map((p) => (
                            <li key={p}>&bull; {p}</li>
                          ))}
                        </ul>
                      </GlassCard>
                      <GlassCard className="p-5 space-y-2">
                        <h4 className="font-display text-sm font-semibold text-zinc-100">
                          Management Recommendations
                        </h4>
                        <ul className="space-y-1.5 text-xs text-zinc-400">
                          {prediction.advisory.management_recommendations.map((m) => (
                            <li key={m}>&bull; {m}</li>
                          ))}
                        </ul>
                      </GlassCard>
                    </div>
                  </>
                ) : (
                  <GlassCard className="p-10 text-center space-y-3">
                    <ScanSearch className="h-8 w-8 text-zinc-500 mx-auto" />
                    <h2 className="font-display text-lg font-semibold text-zinc-100">
                      Upload a leaf photo for AI vision screening
                    </h2>
                    <p className="text-xs text-zinc-400 max-w-md mx-auto leading-relaxed">
                      Images are validated, resized to 224&times;224 via OpenCV, normalized, and
                      classified by a PyTorch MobileNetV3 model fine-tuned on PlantVillage
                      samples.
                    </p>
                  </GlassCard>
                )}
              </div>
            </div>
          )}

          {/* Optional Knowledge Base Browser */}
          {showKb && knowledgeBase && (
            <GlassCard className="p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="font-display text-base font-semibold text-zinc-100">
                  Disease Knowledge Base ({knowledgeBase.entries.length} Classes)
                </h3>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {knowledgeBase.entries.map((entry) => (
                  <div
                    key={entry.label}
                    className="rounded-xl bg-obsidian-950/70 border border-white/[0.08] p-4 space-y-2 text-xs"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-zinc-100">
                        {entry.display_name}
                      </span>
                      <span className="font-mono text-zinc-500">{entry.pathogen_type}</span>
                    </div>
                    <p className="text-zinc-400">
                      <strong className="text-zinc-300">Symptoms:</strong>{' '}
                      {entry.symptoms.join(' ')}
                    </p>
                    <p className="text-zinc-400">
                      <strong className="text-zinc-300">Prevention:</strong>{' '}
                      {entry.prevention_methods.join(' ')}
                    </p>
                  </div>
                ))}
              </div>
            </GlassCard>
          )}

          {/* PyTorch Model Evaluation & Limitations */}
          {modelInfo && (
            <GlassCard className="p-6 space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <h3 className="font-display text-base font-semibold text-zinc-100 flex items-center gap-2">
                  <Cpu className="h-4 w-4 text-emerald-400" />
                  {modelInfo.architecture} — Validation Report
                </h3>
                <span className="text-xs font-mono text-zinc-400">
                  {modelInfo.dataset.total_images} PlantVillage images ({modelInfo.dataset.num_classes}{' '}
                  classes)
                </span>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                <div className="rounded-xl bg-obsidian-950/70 border border-white/[0.07] p-3">
                  <p className="text-zinc-500">Val Accuracy</p>
                  <p className="font-mono text-lg font-bold text-zinc-100 mt-1">
                    {(modelInfo.metrics.val_accuracy * 100).toFixed(2)}%
                  </p>
                </div>
                <div className="rounded-xl bg-obsidian-950/70 border border-white/[0.07] p-3">
                  <p className="text-zinc-500">Precision (Macro)</p>
                  <p className="font-mono text-lg font-bold text-zinc-100 mt-1">
                    {(modelInfo.metrics.val_precision_macro * 100).toFixed(2)}%
                  </p>
                </div>
                <div className="rounded-xl bg-obsidian-950/70 border border-white/[0.07] p-3">
                  <p className="text-zinc-500">Recall (Macro)</p>
                  <p className="font-mono text-lg font-bold text-zinc-100 mt-1">
                    {(modelInfo.metrics.val_recall_macro * 100).toFixed(2)}%
                  </p>
                </div>
                <div className="rounded-xl bg-obsidian-950/70 border border-white/[0.07] p-3">
                  <p className="text-zinc-500">F1-Score (Macro)</p>
                  <p className="font-mono text-lg font-bold text-zinc-100 mt-1">
                    {(modelInfo.metrics.val_f1_macro * 100).toFixed(2)}%
                  </p>
                </div>
              </div>

              <ul className="space-y-1.5 text-xs text-zinc-400">
                {modelInfo.dataset_limitations.map((lim) => (
                  <li key={lim}>&bull; {lim}</li>
                ))}
              </ul>
            </GlassCard>
          )}

          {/* Scan History */}
          {history.length > 0 && (
            <GlassCard className="p-6 space-y-3">
              <h3 className="font-display text-base font-semibold text-zinc-100">
                Recent Leaf Scans
              </h3>
              <div className="space-y-2">
                {history.slice(0, 6).map((item) => (
                  <div
                    key={item.id}
                    className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 rounded-xl bg-white/[0.02] border border-white/[0.06] px-4 py-3 text-xs"
                  >
                    <span className="font-medium text-zinc-100">{item.display_name}</span>
                    <span className="font-mono text-zinc-400">
                      {(item.confidence * 100).toFixed(1)}% &bull;{' '}
                      {new Date(item.created_at).toLocaleString()}
                    </span>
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
