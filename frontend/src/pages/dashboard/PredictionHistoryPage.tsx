import React, { useEffect, useState } from 'react';
import { History, AlertCircle } from 'lucide-react';
import { DashboardLayout } from '@/components/layout/DashboardLayout';
import { GlassCard } from '@/components/ui/GlassCard';
import { Skeleton } from '@/components/ui/Skeleton';
import { PageTransition } from '@/components/ui/PageTransition';
import { dashboardService } from '@/services/dashboardService';
import type { PredictionHistoryItem } from '@/types/farm';

const filterOptions = [
  { label: 'All Modules', value: '' },
  { label: 'Crop Recommendation', value: 'crop' },
  { label: 'Weather & Risk', value: 'risk' },
  { label: 'Harvest Prediction', value: 'harvest' },
  { label: 'Leaf Disease', value: 'disease' },
];

export const PredictionHistoryPage: React.FC = () => {
  const [moduleFilter, setModuleFilter] = useState('');
  const [items, setItems] = useState<PredictionHistoryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    const load = async () => {
      setLoading(true);
      setError(null);
      try {
        const data = await dashboardService.getPredictionHistory(moduleFilter || undefined);
        if (active) setItems(data);
      } catch (err) {
        if (active) setError(err instanceof Error ? err.message : 'Unable to load history.');
      } finally {
        if (active) setLoading(false);
      }
    };
    void load();
    return () => {
      active = false;
    };
  }, [moduleFilter]);

  return (
    <DashboardLayout>
      <PageTransition>
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-5 border-b border-white/[0.08]">
            <div>
              <p className="text-xs font-mono uppercase tracking-[0.16em] text-zinc-500">
                Audit Log
              </p>
              <h1 className="mt-1 font-display text-2xl sm:text-3xl font-bold text-zinc-50">
                Prediction History
              </h1>
            </div>
            <select
              value={moduleFilter}
              onChange={(e) => setModuleFilter(e.target.value)}
              aria-label="Filter predictions by module"
              className="sais-input sm:w-56"
            >
              {filterOptions.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>

          {error && (
            <div className="flex items-start gap-2.5 rounded-xl bg-red-500/10 border border-red-500/25 p-3.5 text-xs text-red-200">
              <AlertCircle className="h-4 w-4 text-red-400 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          {loading ? (
            <Skeleton className="h-48 w-full" />
          ) : items.length === 0 ? (
            <GlassCard className="p-10 text-center space-y-2">
              <History className="h-8 w-8 text-zinc-500 mx-auto" />
              <h2 className="font-display text-lg font-semibold text-zinc-100">
                No prediction history recorded
              </h2>
              <p className="text-xs text-zinc-500 max-w-md mx-auto">
                Your saved runs from Crop Recommendation, Weather Risk, Harvest Prediction, and
                Leaf Disease Detection will appear here in chronological order.
              </p>
            </GlassCard>
          ) : (
            <div className="space-y-3">
              {items.map((item) => (
                <GlassCard key={item.id} className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div>
                    <span className="text-[11px] font-mono uppercase tracking-wider text-emerald-400">
                      {item.module}
                    </span>
                    <h3 className="font-display text-base font-semibold text-zinc-100 mt-0.5">
                      {item.title}
                    </h3>
                    <p className="text-xs text-zinc-400 mt-0.5">{item.summary}</p>
                  </div>
                  <div className="text-xs font-mono text-zinc-400 sm:text-right">
                    {item.confidence_or_score !== null && (
                      <p className="text-zinc-200">Score: {item.confidence_or_score}</p>
                    )}
                    <p className="text-zinc-500 mt-0.5">
                      {new Date(item.created_at).toLocaleString()}
                    </p>
                  </div>
                </GlassCard>
              ))}
            </div>
          )}
        </div>
      </PageTransition>
    </DashboardLayout>
  );
};
