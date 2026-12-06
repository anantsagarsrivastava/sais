import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Mail, MapPin, Send, CheckCircle2, Github, ArrowUp } from 'lucide-react';
import { GlassCard } from '@/components/ui/GlassCard';
import { Button } from '@/components/ui/Button';
import { Logo } from '@/components/ui/Logo';

export const ContactFooter: React.FC = () => {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [message, setMessage] = useState('');
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim() || !email.trim() || !message.trim()) return;
    setSubmitted(true);
    setName('');
    setEmail('');
    setMessage('');
  };

  const scrollToSection = (id: string) => {
    document.querySelector(id)?.scrollIntoView({ behavior: 'smooth' });
  };

  return (
    <>
      {/* Contact Section */}
      <section
        id="contact"
        className="relative py-24 bg-obsidian-900 border-t border-white/[0.06]"
      >
        <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-start">
            <motion.div
              initial={{ opacity: 0, y: 16 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.45 }}
              className="lg:col-span-5 space-y-5"
            >
              <p className="text-xs font-mono uppercase tracking-[0.18em] text-zinc-400">
                Contact
              </p>
              <h2 className="font-display text-3xl sm:text-4xl font-bold text-zinc-50">
                Get in touch with the SAIS team.
              </h2>
              <p className="text-sm sm:text-base text-zinc-400 leading-relaxed">
                Questions about dataset integrations, regional deployments, or technical
                architecture? Reach out directly below.
              </p>

              <div className="space-y-3 pt-2 text-sm text-zinc-400">
                <div className="flex items-center gap-3">
                  <Mail className="h-4 w-4 text-zinc-300" />
                  <span>contact@sais-agri.org (Project Placeholder)</span>
                </div>
                <div className="flex items-center gap-3">
                  <MapPin className="h-4 w-4 text-zinc-300" />
                  <span>Precision Agriculture &amp; Applied AI</span>
                </div>
              </div>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 16 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.45, delay: 0.08 }}
              className="lg:col-span-7"
            >
              <GlassCard className="p-6 sm:p-8">
                {submitted ? (
                  <div className="py-8 text-center space-y-3">
                    <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-full bg-white/[0.06] text-emerald-400 border border-white/15">
                      <CheckCircle2 className="h-5 w-5" />
                    </div>
                    <h3 className="font-display text-xl font-semibold text-zinc-100">
                      Message Received
                    </h3>
                    <p className="text-sm text-zinc-400 max-w-md mx-auto">
                      Thank you for reaching out. Backend contact persistence will connect in the
                      API phase; client-side validation passed cleanly.
                    </p>
                    <Button
                      variant="secondary"
                      size="sm"
                      onClick={() => setSubmitted(false)}
                      className="mt-2"
                    >
                      Send Another Note
                    </Button>
                  </div>
                ) : (
                  <form onSubmit={handleSubmit} className="space-y-4">
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div>
                        <label
                          htmlFor="contact-name"
                          className="block text-xs font-medium text-zinc-400 mb-1.5"
                        >
                          Full Name
                        </label>
                        <input
                          id="contact-name"
                          type="text"
                          required
                          value={name}
                          onChange={(e) => setName(e.target.value)}
                          placeholder="e.g., Aarav Patel"
                          className="sais-input"
                        />
                      </div>
                      <div>
                        <label
                          htmlFor="contact-email"
                          className="block text-xs font-medium text-zinc-400 mb-1.5"
                        >
                          Email Address
                        </label>
                        <input
                          id="contact-email"
                          type="email"
                          required
                          value={email}
                          onChange={(e) => setEmail(e.target.value)}
                          placeholder="farmer@example.com"
                          className="sais-input"
                        />
                      </div>
                    </div>
                    <div>
                      <label
                        htmlFor="contact-msg"
                        className="block text-xs font-medium text-zinc-400 mb-1.5"
                      >
                        Message
                      </label>
                      <textarea
                        id="contact-msg"
                        rows={4}
                        required
                        value={message}
                        onChange={(e) => setMessage(e.target.value)}
                        placeholder="Tell us about your farm workflow or question..."
                        className="sais-input resize-none"
                      />
                    </div>
                    <div className="flex justify-end">
                      <Button type="submit" variant="primary">
                        <Send className="h-4 w-4" />
                        Send Message
                      </Button>
                    </div>
                  </form>
                )}
              </GlassCard>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Minimalist Obsidian Footer */}
      <footer className="bg-obsidian-950 border-t border-white/[0.08] py-12">
        <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-12 gap-8 items-start">
            <div className="md:col-span-5 space-y-3">
              <Logo showSubtext />
              <p className="text-sm font-medium text-zinc-200">
                SMART AGRICULTURE INTELLIGENCE SYSTEM (SAIS)
              </p>
              <p className="text-xs text-zinc-500 leading-relaxed max-w-sm">
                AI-powered agricultural decision-support platform combining machine learning,
                deep learning, weather intelligence, and market analytics.
              </p>
            </div>

            <div className="md:col-span-4 grid grid-cols-2 gap-4 text-sm">
              <div className="space-y-2.5">
                <p className="text-[11px] font-mono uppercase tracking-wider text-zinc-500">
                  Platform
                </p>
                <ul className="space-y-2 text-zinc-400">
                  <li>
                    <button
                      type="button"
                      onClick={() => scrollToSection('#about')}
                      className="hover:text-zinc-100 transition-colors"
                    >
                      About
                    </button>
                  </li>
                  <li>
                    <button
                      type="button"
                      onClick={() => scrollToSection('#features')}
                      className="hover:text-zinc-100 transition-colors"
                    >
                      Features
                    </button>
                  </li>
                  <li>
                    <button
                      type="button"
                      onClick={() => scrollToSection('#how-it-works')}
                      className="hover:text-zinc-100 transition-colors"
                    >
                      How It Works
                    </button>
                  </li>
                </ul>
              </div>
              <div className="space-y-2.5">
                <p className="text-[11px] font-mono uppercase tracking-wider text-zinc-500">
                  Resources
                </p>
                <ul className="space-y-2 text-zinc-400">
                  <li>
                    <button
                      type="button"
                      onClick={() => scrollToSection('#contact')}
                      className="hover:text-zinc-100 transition-colors"
                    >
                      Contact
                    </button>
                  </li>
                  <li>
                    <a
                      href="https://github.com/your-org/sais"
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1.5 hover:text-zinc-100 transition-colors"
                    >
                      <Github className="h-3.5 w-3.5" />
                      GitHub (Placeholder)
                    </a>
                  </li>
                </ul>
              </div>
            </div>

            <div className="md:col-span-3 flex md:justify-end">
              <Button
                variant="secondary"
                size="sm"
                onClick={() => scrollToSection('#home')}
                aria-label="Back to top"
              >
                <ArrowUp className="h-4 w-4" />
                Back to Top
              </Button>
            </div>
          </div>

          <div className="mt-10 pt-6 border-t border-white/[0.06] flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-zinc-500">
            <p>
              &copy; {new Date().getFullYear()} SMART AGRICULTURE INTELLIGENCE SYSTEM (SAIS). All
              rights reserved.
            </p>
            <p>Refined Obsidian UI — Phase 2</p>
          </div>
        </div>
      </footer>
    </>
  );
};
