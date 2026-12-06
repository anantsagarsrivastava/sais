import React from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, Compass, Sprout, CloudRainWind, ScanEye } from 'lucide-react';
import { ResponsiveContainer, AreaChart, Area } from 'recharts';
import { Button } from '@/components/ui/Button';

const previewTrendData = [
  { day: 'Mon', idx: 44 },
  { day: 'Tue', idx: 50 },
  { day: 'Wed', idx: 47 },
  { day: 'Thu', idx: 59 },
  { day: 'Fri', idx: 63 },
  { day: 'Sat', idx: 61 },
  { day: 'Sun', idx: 72 },
];

export const HeroSection: React.FC = () => {
  const navigate = useNavigate();

  const scrollToFeatures = () => {
    document.querySelector('#features')?.scrollIntoView({ behavior: 'smooth' });
  };

  return (
    <section
      id="home"
      className="relative min-h-screen flex items-center overflow-hidden pt-24 pb-20 lg:pt-28 bg-obsidian-950"
    >
      {/* Atmospheric desaturated farmland photography */}
      <div className="absolute inset-0 z-0">
        <img
          src="/images/hero-farmland.jpg"
          alt="Farmland landscape at sunrise"
          className="h-full w-full object-cover object-center scale-105 saturate-[0.65] brightness-[0.55]"
        />
        <div className="absolute inset-0 bg-hero-vignette" />
        <div className="absolute inset-0 bg-gradient-to-t from-obsidian-950 via-obsidian-950/20 to-obsidian-950/75" />
      </div>

      <div className="relative z-10 mx-auto max-w-6xl w-full px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 lg:gap-10 items-center">
          {/* Left Column — Editorial Typography & CTAs */}
          <div className="lg:col-span-7 space-y-6">
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.45 }}
              className="inline-flex items-center gap-2.5 text-xs font-mono uppercase tracking-[0.2em] text-zinc-300"
            >
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
              SMART AGRICULTURE INTELLIGENCE SYSTEM
            </motion.div>

            <motion.h1
              initial={{ opacity: 0, y: 18 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.55, delay: 0.08 }}
              className="font-display text-4xl sm:text-5xl xl:text-[3.5rem] font-bold tracking-tight leading-[1.06] text-zinc-50"
            >
              SMARTER FARMING.
              <br />
              BETTER HARVESTS.
              <br />
              <span className="text-zinc-400">A BETTER FUTURE.</span>
            </motion.h1>

            <motion.p
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.55, delay: 0.16 }}
              className="max-w-xl text-base sm:text-lg text-zinc-300/90 leading-relaxed font-normal"
            >
              An intelligent agricultural platform combining artificial intelligence, weather
              intelligence and real-time market insights to empower modern farmers.
            </motion.p>

            <motion.div
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.55, delay: 0.24 }}
              className="flex flex-wrap items-center gap-3.5 pt-2"
            >
              <Button variant="primary" size="lg" onClick={scrollToFeatures}>
                <Compass className="h-4 w-4" />
                Explore Platform
              </Button>
              <Button variant="secondary" size="lg" onClick={() => navigate('/register')}>
                Get Started
                <ArrowRight className="h-4 w-4" />
              </Button>
            </motion.div>
          </div>

          {/* Right Column — Single Refined Architectural Field Console Card */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.65, delay: 0.22 }}
            className="lg:col-span-5"
          >
            <div className="glass-card rounded-2xl p-6 space-y-5 border border-white/10">
              {/* Console Header */}
              <div className="flex items-center justify-between pb-4 border-b border-white/[0.08]">
                <div>
                  <p className="text-[11px] font-mono uppercase tracking-[0.16em] text-zinc-400">
                    System Overview
                  </p>
                  <h2 className="font-display text-base font-semibold text-zinc-100 mt-0.5">
                    SAIS Intelligence Stack
                  </h2>
                </div>
                <span className="inline-flex items-center gap-1.5 rounded-full bg-white/[0.05] px-2.5 py-1 text-[11px] font-mono text-zinc-300 border border-white/10">
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                  Modular AI
                </span>
              </div>

              {/* Clean Module Rows */}
              <div className="space-y-3">
                <div className="flex items-start gap-3.5 rounded-xl bg-white/[0.03] p-3.5 border border-white/[0.06]">
                  <Sprout className="h-4 w-4 text-zinc-300 mt-0.5 shrink-0" />
                  <div className="min-w-0">
                    <div className="flex items-center justify-between gap-2">
                      <p className="text-sm font-medium text-zinc-100">Crop &amp; Soil Engine</p>
                      <span className="text-[11px] font-mono text-zinc-400">SHAP + XGBoost</span>
                    </div>
                    <p className="text-xs text-zinc-400 mt-1 leading-relaxed">
                      Matches NPK, pH, and climate features to optimal crop rankings.
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-3.5 rounded-xl bg-white/[0.03] p-3.5 border border-white/[0.06]">
                  <CloudRainWind className="h-4 w-4 text-zinc-300 mt-0.5 shrink-0" />
                  <div className="min-w-0">
                    <div className="flex items-center justify-between gap-2">
                      <p className="text-sm font-medium text-zinc-100">Weather &amp; Market Signals</p>
                      <span className="text-[11px] font-mono text-zinc-400">Open-Meteo</span>
                    </div>
                    <p className="text-xs text-zinc-400 mt-1 leading-relaxed">
                      Tracks field hazard indices alongside historical mandi price curves.
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-3.5 rounded-xl bg-white/[0.03] p-3.5 border border-white/[0.06]">
                  <ScanEye className="h-4 w-4 text-zinc-300 mt-0.5 shrink-0" />
                  <div className="min-w-0">
                    <div className="flex items-center justify-between gap-2">
                      <p className="text-sm font-medium text-zinc-100">Leaf Vision Screening</p>
                      <span className="text-[11px] font-mono text-zinc-400">PyTorch CNN</span>
                    </div>
                    <p className="text-xs text-zinc-400 mt-1 leading-relaxed">
                      Confidence-calibrated leaf image analysis with prevention guides.
                    </p>
                  </div>
                </div>
              </div>

              {/* Minimalist Sparkline Footer */}
              <div className="pt-2">
                <div className="flex items-center justify-between text-[11px] font-mono text-zinc-500 mb-1.5">
                  <span>SIGNAL TELEMETRY PREVIEW</span>
                  <span className="text-emerald-400/90">7-DAY TREND</span>
                </div>
                <div className="h-14 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={previewTrendData}>
                      <defs>
                        <linearGradient id="obsidianSpark" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="0%" stopColor="#10B981" stopOpacity={0.28} />
                          <stop offset="100%" stopColor="#10B981" stopOpacity={0.0} />
                        </linearGradient>
                      </defs>
                      <Area
                        type="monotone"
                        dataKey="idx"
                        stroke="#D4D4D8"
                        strokeWidth={1.75}
                        fill="url(#obsidianSpark)"
                        isAnimationActive={true}
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  );
};
