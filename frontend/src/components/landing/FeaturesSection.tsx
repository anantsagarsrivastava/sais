import React, { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Sprout,
  CloudLightning,
  LineChart,
  CalendarClock,
  ScanSearch,
  MapPinned,
  ArrowUpRight,
  Check,
} from 'lucide-react';
import { GlassCard } from '@/components/ui/GlassCard';
import { Modal } from '@/components/ui/Modal';

interface FeatureItem {
  id: string;
  title: string;
  tag: string;
  description: string;
  icon: React.ComponentType<{ className?: string }>;
  spanClass: string;
  inputs: string[];
  outputs: string[];
  tech: string;
}

const features: FeatureItem[] = [
  {
    id: 'crop-rec',
    title: 'AI Crop Recommendation',
    tag: 'Supervised ML',
    description:
      'Matches soil NPK levels, pH, temperature, humidity, and rainfall to suitable crops with ranked probabilities and SHAP explainability.',
    icon: Sprout,
    spanClass: 'lg:col-span-7',
    inputs: ['Nitrogen, Phosphorus, Potassium', 'Soil pH & Rainfall', 'Temperature & Humidity'],
    outputs: ['Top recommended crop & alternatives', 'Class probabilities', 'SHAP feature drivers'],
    tech: 'Scikit-learn (Decision Tree, Random Forest) & XGBoost',
  },
  {
    id: 'weather-risk',
    title: 'Weather & Risk Intelligence',
    tag: 'Live Telemetry',
    description:
      'Connects farm coordinates to real-time forecasts to assess drought, waterlogging, heat stress, wind damage, and fungal-favourable conditions.',
    icon: CloudLightning,
    spanClass: 'lg:col-span-5',
    inputs: ['Farm latitude & longitude', 'Open-Meteo live & 7-day forecast', 'Crop & irrigation profile'],
    outputs: ['Overall & per-hazard risk scores', 'Low / Medium / High levels', 'Actionable precautions'],
    tech: 'Open-Meteo API + Transparent Risk Scoring',
  },
  {
    id: 'market-intel',
    title: 'Crop Market Intelligence',
    tag: 'Market Analytics',
    description:
      'Tracks historical minimum, maximum, and modal prices across states, districts, and mandis, plus market comparisons and CSV ingestion.',
    icon: LineChart,
    spanClass: 'lg:col-span-4',
    inputs: ['Crop, State, District, Market', 'Agmarknet / data.gov.in or CSV upload'],
    outputs: ['Historical price curves', 'Cross-market comparisons', 'Clearly labeled forecast bands'],
    tech: 'Agmarknet Integration, Pandas & Time-Series Modeling',
  },
  {
    id: 'harvest-pred',
    title: 'Harvest Prediction',
    tag: 'Regression ML',
    description:
      'Estimates expected harvest window, crop duration, and yield uncertainty using sowing dates, soil health, and regional climate factors.',
    icon: CalendarClock,
    spanClass: 'lg:col-span-4',
    inputs: ['Crop type & sowing date', 'Soil conditions & irrigation', 'Weather context'],
    outputs: ['Estimated harvest date & duration', 'Yield estimate & uncertainty interval', 'Key drivers'],
    tech: 'Linear Regression, Random Forest & XGBoost Regressor',
  },
  {
    id: 'leaf-disease',
    title: 'AI Leaf Disease Detection',
    tag: 'Computer Vision',
    description:
      'Preprocesses leaf photographs and classifies potential plant diseases with confidence thresholds, low-confidence alerts, and care guides.',
    icon: ScanSearch,
    spanClass: 'lg:col-span-4',
    inputs: ['Uploaded leaf image (JPG/PNG)', 'Optional farm context'],
    outputs: ['Predicted condition & confidence', 'Low-confidence advisory warning', 'Prevention & management KB'],
    tech: 'PyTorch Transfer Learning (MobileNet / EfficientNet / ResNet) + OpenCV',
  },
  {
    id: 'farm-mgmt',
    title: 'Smart Farm Management',
    tag: 'PostgreSQL Core',
    description:
      'Manage multiple farms with dedicated soil nutrient logs, crop rotation histories, and automated location-linked weather synchronization.',
    icon: MapPinned,
    spanClass: 'lg:col-span-12',
    inputs: ['Farm area, state, district', 'Soil type, NPK, pH, irrigation', 'Sowing & previous crops'],
    outputs: ['User-isolated farm profiles', 'Soil trend tracking', 'Unified prediction history'],
    tech: 'FastAPI, SQLAlchemy ORM & PostgreSQL 16',
  },
];

export const FeaturesSection: React.FC = () => {
  const [selectedFeature, setSelectedFeature] = useState<FeatureItem | null>(null);

  return (
    <section id="features" className="relative py-24 sm:py-28 bg-obsidian-950 border-t border-white/[0.06]">
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: '-80px' }}
          transition={{ duration: 0.45 }}
          className="flex flex-col md:flex-row md:items-end justify-between gap-6"
        >
          <div className="max-w-2xl">
            <p className="text-xs font-mono uppercase tracking-[0.18em] text-zinc-400">
              Platform Capabilities
            </p>
            <h2 className="mt-3 font-display text-3xl sm:text-4xl font-bold text-zinc-50">
              Six specialized engines, built around your fields.
            </h2>
          </div>
          <p className="max-w-sm text-sm text-zinc-400 leading-relaxed">
            Click any module to inspect its inputs, outputs, and underlying modeling pipeline.
          </p>
        </motion.div>

        {/* Asymmetric Bento Grid */}
        <div className="mt-12 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-12 gap-4">
          {features.map((feature, index) => {
            const Icon = feature.icon;
            const isWideBanner = feature.id === 'farm-mgmt';

            return (
              <GlassCard
                key={feature.id}
                hoverable
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, margin: '-50px' }}
                transition={{ duration: 0.4, delay: index * 0.05 }}
                onClick={() => setSelectedFeature(feature)}
                className={`group cursor-pointer flex ${
                  isWideBanner
                    ? 'flex-col md:flex-row md:items-center justify-between gap-6'
                    : 'flex-col justify-between'
                } ${feature.spanClass}`}
              >
                <div className={isWideBanner ? 'max-w-2xl' : ''}>
                  <div className="flex items-center justify-between gap-3">
                    <div className="flex items-center gap-3">
                      <Icon className="h-5 w-5 text-zinc-300 group-hover:text-emerald-400 transition-colors" />
                      <span className="text-[11px] font-mono uppercase tracking-wider text-zinc-500">
                        {feature.tag}
                      </span>
                    </div>
                    {!isWideBanner && (
                      <ArrowUpRight className="h-4 w-4 text-zinc-600 group-hover:text-zinc-200 transition-colors" />
                    )}
                  </div>

                  <h3 className="mt-4 font-display text-xl font-semibold text-zinc-100">
                    {feature.title}
                  </h3>
                  <p className="mt-2.5 text-sm text-zinc-400 leading-relaxed">
                    {feature.description}
                  </p>
                </div>

                {isWideBanner && (
                  <div className="flex items-center gap-4 shrink-0">
                    <div className="hidden sm:flex items-center gap-2 text-xs font-mono text-zinc-400 bg-white/[0.03] border border-white/[0.07] px-3.5 py-2 rounded-lg">
                      <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                      11 Relational Tables
                    </div>
                    <span className="inline-flex items-center gap-1.5 text-xs font-medium text-zinc-300 group-hover:text-zinc-50 transition-colors">
                      Inspect module
                      <ArrowUpRight className="h-4 w-4" />
                    </span>
                  </div>
                )}
              </GlassCard>
            );
          })}
        </div>
      </div>

      {/* Module Inspection Modal */}
      <Modal
        isOpen={Boolean(selectedFeature)}
        onClose={() => setSelectedFeature(null)}
        title={selectedFeature?.title}
      >
        {selectedFeature && (
          <div className="space-y-4 text-sm">
            <p className="text-zinc-300 leading-relaxed">{selectedFeature.description}</p>

            <div className="rounded-xl bg-obsidian-950/70 p-4 border border-white/[0.08]">
              <p className="text-[11px] font-mono uppercase tracking-wider text-zinc-400 mb-2.5">
                Required Inputs
              </p>
              <ul className="space-y-2">
                {selectedFeature.inputs.map((item) => (
                  <li key={item} className="flex items-center gap-2.5 text-zinc-200">
                    <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="rounded-xl bg-obsidian-950/70 p-4 border border-white/[0.08]">
              <p className="text-[11px] font-mono uppercase tracking-wider text-zinc-400 mb-2.5">
                Generated Outputs
              </p>
              <ul className="space-y-2">
                {selectedFeature.outputs.map((item) => (
                  <li key={item} className="flex items-center gap-2.5 text-zinc-200">
                    <Check className="h-3.5 w-3.5 text-zinc-400 shrink-0" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="text-xs text-zinc-400 pt-1">
              <strong className="text-zinc-200">Architecture:</strong> {selectedFeature.tech}
            </div>
          </div>
        )}
      </Modal>
    </section>
  );
};
