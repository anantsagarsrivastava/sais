import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Layers } from 'lucide-react';
import { DashboardLayout } from '@/components/layout/DashboardLayout';
import { GlassCard } from '@/components/ui/GlassCard';
import { Button } from '@/components/ui/Button';
import { PageTransition } from '@/components/ui/PageTransition';

interface ModuleComingSoonPageProps {
  title: string;
  phaseLabel: string;
  description: string;
}

export const ModuleComingSoonPage: React.FC<ModuleComingSoonPageProps> = ({
  title,
  phaseLabel,
  description,
}) => {
  const navigate = useNavigate();

  return (
    <DashboardLayout>
      <PageTransition>
        <div className="max-w-2xl mx-auto py-12">
          <GlassCard className="p-8 space-y-5 text-center">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl bg-white/[0.04] border border-white/10 text-zinc-300">
              <Layers className="h-5 w-5" />
            </div>
            <span className="inline-block rounded-full bg-white/[0.05] border border-white/10 px-3 py-0.5 text-[11px] font-mono uppercase tracking-wider text-zinc-400">
              {phaseLabel}
            </span>
            <h1 className="font-display text-2xl font-bold text-zinc-50">{title}</h1>
            <p className="text-sm text-zinc-400 leading-relaxed">{description}</p>
            <div className="flex justify-center gap-3 pt-2">
              <Button variant="primary" size="sm" onClick={() => navigate('/dashboard')}>
                <ArrowLeft className="h-4 w-4" />
                Back to Dashboard
              </Button>
              <Button variant="secondary" size="sm" onClick={() => navigate('/farms')}>
                Manage My Farms
              </Button>
            </div>
          </GlassCard>
        </div>
      </PageTransition>
    </DashboardLayout>
  );
};
