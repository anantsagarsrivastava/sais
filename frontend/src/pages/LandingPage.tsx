import React from 'react';
import { PageTransition } from '@/components/ui/PageTransition';
import { Navbar } from '@/components/landing/Navbar';
import { HeroSection } from '@/components/landing/HeroSection';
import { FeaturesSection } from '@/components/landing/FeaturesSection';
import { HowItWorksSection } from '@/components/landing/HowItWorksSection';
import { AboutSection } from '@/components/landing/AboutSection';
import { ContactFooter } from '@/components/landing/ContactFooter';

export const LandingPage: React.FC = () => {
  return (
    <PageTransition>
      <div className="min-h-screen bg-obsidian-950 text-zinc-50">
        <Navbar />
        <main>
          <HeroSection />
          <FeaturesSection />
          <HowItWorksSection />
          <AboutSection />
        </main>
        <ContactFooter />
      </div>
    </PageTransition>
  );
};
