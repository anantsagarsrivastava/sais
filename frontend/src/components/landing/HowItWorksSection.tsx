import React from 'react';
import { motion } from 'framer-motion';

const workflowSteps = [
  {
    step: '01',
    title: 'Farmer Registration',
    description:
      'Create a private account secured with Argon2 password hashing and scoped JWT sessions.',
  },
  {
    step: '02',
    title: 'Farm Profile',
    description:
      'Register farm locations, acreage, irrigation setup, crop history, and soil NPK/pH logs.',
  },
  {
    step: '03',
    title: 'Data Analysis',
    description:
      'Enrich your field records automatically with Open-Meteo forecasts and authentic mandi prices.',
  },
  {
    step: '04',
    title: 'AI Predictions',
    description:
      'Run ML classifiers, regression models, and PyTorch leaf vision with transparent confidence.',
  },
  {
    step: '05',
    title: 'Agricultural Recommendations',
    description:
      'Receive consolidated, farm-specific guidance grounded strictly in real observed outputs.',
  },
];

export const HowItWorksSection: React.FC = () => {
  return (
    <section
      id="how-it-works"
      className="relative py-24 sm:py-28 bg-obsidian-900 border-t border-white/[0.06]"
    >
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: '-80px' }}
          transition={{ duration: 0.45 }}
          className="max-w-2xl"
        >
          <p className="text-xs font-mono uppercase tracking-[0.18em] text-zinc-400">
            Workflow
          </p>
          <h2 className="mt-3 font-display text-3xl sm:text-4xl font-bold text-zinc-50">
            How SAIS works from field setup to harvest.
          </h2>
        </motion.div>

        {/* Clean Architectural 5-Step Grid with Hairline Dividers */}
        <div className="mt-14 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 border-t border-white/[0.08]">
          {workflowSteps.map((item, idx) => (
            <motion.div
              key={item.step}
              initial={{ opacity: 0, y: 18 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: '-50px' }}
              transition={{ duration: 0.4, delay: idx * 0.06 }}
              className="group pt-8 pb-6 lg:pr-6 border-b lg:border-b-0 lg:border-r last:border-r-0 last:border-b-0 border-white/[0.08] lg:pl-6 first:lg:pl-0"
            >
              <div className="flex items-center justify-between">
                <span className="font-mono text-xs text-zinc-500 group-hover:text-emerald-400 transition-colors">
                  {item.step}
                </span>
                <span className="h-1.5 w-1.5 rounded-full bg-zinc-700 group-hover:bg-emerald-400 transition-colors" />
              </div>
              <h3 className="mt-5 font-display text-base font-semibold text-zinc-100">
                {item.title}
              </h3>
              <p className="mt-2.5 text-sm text-zinc-400 leading-relaxed">
                {item.description}
              </p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
};
