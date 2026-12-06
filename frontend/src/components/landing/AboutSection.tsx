import React from 'react';
import { motion } from 'framer-motion';
import { AnimatedCounter } from '@/components/ui/AnimatedCounter';

const architectureStats = [
  { label: 'Core AI Modules', value: 6, suffix: '' },
  { label: 'Database Tables', value: 11, suffix: '' },
  { label: 'Weather Risk Vectors', value: 5, suffix: '' },
  { label: 'Private Farm Isolation', value: 100, suffix: '%' },
];

export const AboutSection: React.FC = () => {
  return (
    <section
      id="about"
      className="relative py-24 sm:py-28 bg-obsidian-950 border-t border-white/[0.06]"
    >
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
          {/* Left Editorial Photograph */}
          <motion.div
            initial={{ opacity: 0, y: 18 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: '-80px' }}
            transition={{ duration: 0.55 }}
            className="lg:col-span-5"
          >
            <div className="relative rounded-2xl overflow-hidden border border-white/10 shadow-glass">
              <img
                src="/images/about-crops.jpg"
                alt="Healthy green crop leaves with morning dew"
                className="w-full h-[400px] object-cover saturate-[0.82] brightness-[0.85]"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-obsidian-950 via-transparent to-transparent" />
              <div className="absolute bottom-4 left-4 right-4 rounded-xl bg-obsidian-950/80 backdrop-blur-md p-4 border border-white/10">
                <p className="text-[11px] font-mono uppercase tracking-wider text-zinc-400">
                  Applied Data Science
                </p>
                <p className="mt-1 text-xs sm:text-sm text-zinc-200 leading-relaxed">
                  Scikit-learn, XGBoost, PyTorch, Open-Meteo, and PostgreSQL united in one
                  transparent decision engine.
                </p>
              </div>
            </div>
          </motion.div>

          {/* Right Narrative + Minimalist Metrics */}
          <motion.div
            initial={{ opacity: 0, y: 18 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: '-80px' }}
            transition={{ duration: 0.55, delay: 0.08 }}
            className="lg:col-span-7 space-y-6"
          >
            <p className="text-xs font-mono uppercase tracking-[0.18em] text-zinc-400">
              About SAIS
            </p>
            <h2 className="font-display text-3xl sm:text-4xl font-bold text-zinc-50 leading-tight">
              Built for evidence-based agricultural decisions—never guesswork.
            </h2>
            <p className="text-base text-zinc-400 leading-relaxed">
              <strong className="text-zinc-200 font-medium">
                SMART AGRICULTURE INTELLIGENCE SYSTEM (SAIS)
              </strong>{' '}
              brings together machine learning, deep learning computer vision, weather telemetry,
              and mandi market records in a workspace designed for clarity.
            </p>
            <p className="text-sm text-zinc-400 leading-relaxed">
              Every recommendation surfaces real model probabilities, SHAP feature drivers, or
              low-confidence warnings when data is uncertain—keeping farmers in full control of
              their private farm records.
            </p>

            {/* Hairline Metric Strip */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-6 pt-6 border-t border-white/[0.08]">
              {architectureStats.map((stat) => (
                <div key={stat.label}>
                  <div className="text-2xl sm:text-3xl font-semibold text-zinc-50">
                    <AnimatedCounter target={stat.value} suffix={stat.suffix} />
                  </div>
                  <p className="mt-1 text-xs text-zinc-500">{stat.label}</p>
                </div>
              ))}
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  );
};
