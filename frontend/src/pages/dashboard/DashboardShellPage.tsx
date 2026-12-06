import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { LogOut, MapPin, User, Database, Sprout } from 'lucide-react';
import { PageTransition } from '@/components/ui/PageTransition';
import { GlassCard } from '@/components/ui/GlassCard';
import { Button } from '@/components/ui/Button';
import { Logo } from '@/components/ui/Logo';
import { useAuth } from '@/context/AuthContext';

/**
 * Protected Dashboard entry shell for Phase 3.
 * Expanded in Phase 5 with full sidebar navigation, Farm Profiles, and live charts.
 */
export const DashboardShellPage: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  return (
    <PageTransition>
      <div className="min-h-screen bg-obsidian-950 text-zinc-50">
        <header className="glass-nav sticky top-0 z-30">
          <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3.5 sm:px-6">
            <Link to="/">
              <Logo showSubtext />
            </Link>
            <div className="flex items-center gap-2.5">
              <Button variant="secondary" size="sm" onClick={() => navigate('/profile')}>
                <User className="h-3.5 w-3.5" />
                Profile
              </Button>
              <Button variant="ghost" size="sm" onClick={handleLogout}>
                <LogOut className="h-3.5 w-3.5" />
                Logout
              </Button>
            </div>
          </div>
        </header>

        <main className="mx-auto max-w-6xl px-4 py-12 sm:px-6 space-y-8">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 border-b border-white/[0.08] pb-6">
            <div>
              <p className="text-xs font-mono uppercase tracking-[0.16em] text-zinc-400">
                Protected Session Active
              </p>
              <h1 className="mt-2 font-display text-3xl font-bold text-zinc-50">
                Welcome back, {user?.full_name}
              </h1>
              <p className="mt-1.5 inline-flex items-center gap-1.5 text-sm text-zinc-400">
                <MapPin className="h-4 w-4 text-zinc-500" />
                {user?.location}
              </p>
            </div>
            <Button variant="primary" size="sm" onClick={() => navigate('/profile')}>
              Edit Farmer Profile
            </Button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <GlassCard className="p-6 space-y-3 border border-white/10">
              <div className="flex items-center gap-2.5 text-zinc-200">
                <Database className="h-4 w-4 text-emerald-400" />
                <h2 className="font-display text-base font-semibold">
                  Phase 4 Next: PostgreSQL Database
                </h2>
              </div>
              <p className="text-sm text-zinc-400 leading-relaxed">
                Authentication is live with Argon2 password hashing and JWT tokens. In Phase 4,
                we will migrate persistence to PostgreSQL 16 with all 11 agricultural tables.
              </p>
            </GlassCard>

            <GlassCard className="p-6 space-y-3 border border-white/10">
              <div className="flex items-center gap-2.5 text-zinc-200">
                <Sprout className="h-4 w-4 text-zinc-300" />
                <h2 className="font-display text-base font-semibold">
                  Phase 5–10 Next: Farms &amp; AI Modules
                </h2>
              </div>
              <p className="text-sm text-zinc-400 leading-relaxed">
                No fake farm statistics are shown here. Once Phases 4–5 are built, your real
                farm profiles, weather telemetry, and prediction insights will populate this view.
              </p>
            </GlassCard>
          </div>
        </main>
      </div>
    </PageTransition>
  );
};
