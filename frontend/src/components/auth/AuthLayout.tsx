import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';
import { Logo } from '@/components/ui/Logo';
import { GlassCard } from '@/components/ui/GlassCard';
import { PageTransition } from '@/components/ui/PageTransition';

interface AuthLayoutProps {
  title: string;
  subtitle: string;
  children: React.ReactNode;
  footer?: React.ReactNode;
}

export const AuthLayout: React.FC<AuthLayoutProps> = ({
  title,
  subtitle,
  children,
  footer,
}) => {
  return (
    <PageTransition>
      <div className="min-h-screen bg-obsidian-950 text-zinc-50 flex flex-col justify-between px-4 py-8 sm:px-6">
        {/* Top bar */}
        <div className="mx-auto w-full max-w-6xl flex items-center justify-between">
          <Link to="/" aria-label="Return to SAIS home">
            <Logo showSubtext />
          </Link>
          <Link
            to="/"
            className="inline-flex items-center gap-1.5 text-xs font-medium text-zinc-400 hover:text-zinc-100 transition-colors"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Back to home
          </Link>
        </div>

        {/* Main Card */}
        <div className="mx-auto w-full max-w-md my-10">
          <GlassCard className="p-7 sm:p-8 border border-white/10">
            <div className="mb-6 space-y-1.5">
              <h1 className="font-display text-2xl font-bold text-zinc-50">{title}</h1>
              <p className="text-sm text-zinc-400 leading-relaxed">{subtitle}</p>
            </div>
            {children}
            {footer && (
              <div className="mt-6 pt-5 border-t border-white/[0.08] text-center text-xs text-zinc-400">
                {footer}
              </div>
            )}
          </GlassCard>
        </div>

        <p className="text-center text-xs text-zinc-600">
          SMART AGRICULTURE INTELLIGENCE SYSTEM (SAIS)
        </p>
      </div>
    </PageTransition>
  );
};
