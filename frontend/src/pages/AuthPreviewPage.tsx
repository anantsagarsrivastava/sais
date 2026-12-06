import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Lock, ShieldCheck } from 'lucide-react';
import { PageTransition } from '@/components/ui/PageTransition';
import { GlassCard } from '@/components/ui/GlassCard';
import { Button } from '@/components/ui/Button';
import { Logo } from '@/components/ui/Logo';

interface AuthPreviewPageProps {
  mode: 'login' | 'register';
}

export const AuthPreviewPage: React.FC<AuthPreviewPageProps> = ({ mode }) => {
  const navigate = useNavigate();

  return (
    <PageTransition>
      <div className="min-h-screen bg-obsidian-950 flex flex-col items-center justify-center px-4 py-12">
        <div className="w-full max-w-md space-y-6">
          <div className="flex justify-center">
            <Logo showSubtext />
          </div>

          <GlassCard className="p-8 text-center space-y-5 border border-white/10">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl bg-white/[0.04] text-zinc-200 border border-white/10">
              {mode === 'login' ? (
                <Lock className="h-5 w-5" />
              ) : (
                <ShieldCheck className="h-5 w-5" />
              )}
            </div>

            <div className="space-y-2">
              <span className="inline-block rounded-full bg-white/[0.05] border border-white/10 px-3 py-0.5 text-[11px] font-mono uppercase tracking-wider text-zinc-400">
                Scheduled for Phase 3
              </span>
              <h1 className="font-display text-2xl font-bold text-zinc-50">
                {mode === 'login' ? 'Farmer Sign In' : 'Create Farmer Account'}
              </h1>
              <p className="text-sm text-zinc-400 leading-relaxed">
                {mode === 'login'
                  ? 'Full JWT authentication, Remember Me, and Password Reset flows will be built in Phase 3.'
                  : 'Farmer Registration with Argon2 password hashing and protected dashboard routing will be built in Phase 3.'}
              </p>
            </div>

            <div className="flex flex-col sm:flex-row gap-3 pt-2 justify-center">
              <Button variant="primary" onClick={() => navigate('/')}>
                <ArrowLeft className="h-4 w-4" />
                Back to Landing Page
              </Button>
              <Button
                variant="secondary"
                onClick={() => navigate(mode === 'login' ? '/register' : '/login')}
              >
                {mode === 'login' ? 'View Registration Route' : 'View Login Route'}
              </Button>
            </div>
          </GlassCard>
        </div>
      </div>
    </PageTransition>
  );
};
