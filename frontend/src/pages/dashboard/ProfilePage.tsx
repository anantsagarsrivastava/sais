import React, { useEffect, useState } from 'react';
import {
  CheckCircle2,
  AlertCircle,
  Loader2,
  Save,
  User,
} from 'lucide-react';
import { DashboardLayout } from '@/components/layout/DashboardLayout';
import { PageTransition } from '@/components/ui/PageTransition';
import { GlassCard } from '@/components/ui/GlassCard';
import { Button } from '@/components/ui/Button';
import { useAuth } from '@/context/AuthContext';
import { ApiRequestError } from '@/services/api';

export const ProfilePage: React.FC = () => {
  const { user, updateProfile } = useAuth();

  const [fullName, setFullName] = useState(user?.full_name || '');
  const [phoneNumber, setPhoneNumber] = useState(user?.phone_number || '');
  const [location, setLocation] = useState(user?.location || '');
  const [primaryState, setPrimaryState] = useState(user?.primary_state || '');
  const [primaryDistrict, setPrimaryDistrict] = useState(user?.primary_district || '');
  const [preferredUnits, setPreferredUnits] = useState<'metric' | 'imperial'>(
    user?.preferred_units || 'metric'
  );
  const [experienceYears, setExperienceYears] = useState(
    user?.experience_years !== null && user?.experience_years !== undefined
      ? String(user.experience_years)
      : ''
  );
  const [bio, setBio] = useState(user?.bio || '');

  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [savedNotice, setSavedNotice] = useState<string | null>(null);

  useEffect(() => {
    if (!user) return;
    setFullName(user.full_name);
    setPhoneNumber(user.phone_number);
    setLocation(user.location);
    setPrimaryState(user.primary_state || '');
    setPrimaryDistrict(user.primary_district || '');
    setPreferredUnits(user.preferred_units || 'metric');
    setExperienceYears(
      user.experience_years !== null && user.experience_years !== undefined
        ? String(user.experience_years)
        : ''
    );
    setBio(user.bio || '');
  }, [user]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSavedNotice(null);
    setSaving(true);

    try {
      await updateProfile({
        full_name: fullName.trim(),
        phone_number: phoneNumber.trim(),
        location: location.trim(),
        primary_state: primaryState.trim() || null,
        primary_district: primaryDistrict.trim() || null,
        preferred_units: preferredUnits,
        experience_years: experienceYears ? Number(experienceYears) : null,
        bio: bio.trim() || null,
      });
      setSavedNotice('Profile settings saved to PostgreSQL.');
    } catch (err) {
      setError(
        err instanceof ApiRequestError
          ? err.message
          : 'Unable to save profile changes.'
      );
    } finally {
      setSaving(false);
    }
  };

  return (
    <DashboardLayout>
      <PageTransition>
        <div className="max-w-3xl space-y-6">
          <div className="flex items-center gap-4 pb-5 border-b border-white/[0.08]">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-white/[0.04] border border-white/10 text-zinc-200">
              <User className="h-5 w-5" />
            </div>
            <div>
              <h1 className="font-display text-2xl font-bold text-zinc-50">
                Profile &amp; Settings
              </h1>
              <p className="text-sm text-zinc-400">
                Manage your personal account details and regional farming preferences.
              </p>
            </div>
          </div>

          <GlassCard className="p-6 sm:p-8 border border-white/10">
            <form onSubmit={handleSave} className="space-y-5">
              {error && (
                <div
                  role="alert"
                  className="flex items-start gap-2.5 rounded-xl bg-red-500/10 border border-red-500/25 p-3.5 text-xs text-red-200"
                >
                  <AlertCircle className="h-4 w-4 text-red-400 shrink-0 mt-0.5" />
                  <span>{error}</span>
                </div>
              )}

              {savedNotice && (
                <div className="flex items-start gap-2.5 rounded-xl bg-white/[0.04] border border-white/15 p-3.5 text-xs text-zinc-200">
                  <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
                  <span>{savedNotice}</span>
                </div>
              )}

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label htmlFor="prof-name" className="block text-xs font-medium text-zinc-400 mb-1.5">
                    Full Name
                  </label>
                  <input
                    id="prof-name"
                    type="text"
                    required
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    className="sais-input"
                  />
                </div>
                <div>
                  <label htmlFor="prof-email" className="block text-xs font-medium text-zinc-400 mb-1.5">
                    Email Address
                  </label>
                  <input
                    id="prof-email"
                    type="email"
                    disabled
                    value={user?.email || ''}
                    className="w-full rounded-xl bg-obsidian-900/60 border border-white/[0.06] px-4 py-2.5 text-sm text-zinc-500 cursor-not-allowed"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label htmlFor="prof-phone" className="block text-xs font-medium text-zinc-400 mb-1.5">
                    Phone Number
                  </label>
                  <input
                    id="prof-phone"
                    type="tel"
                    required
                    value={phoneNumber}
                    onChange={(e) => setPhoneNumber(e.target.value)}
                    className="sais-input"
                  />
                </div>
                <div>
                  <label htmlFor="prof-location" className="block text-xs font-medium text-zinc-400 mb-1.5">
                    Location
                  </label>
                  <input
                    id="prof-location"
                    type="text"
                    required
                    value={location}
                    onChange={(e) => setLocation(e.target.value)}
                    className="sais-input"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label htmlFor="prof-state" className="block text-xs font-medium text-zinc-400 mb-1.5">
                    Primary State
                  </label>
                  <input
                    id="prof-state"
                    type="text"
                    value={primaryState}
                    onChange={(e) => setPrimaryState(e.target.value)}
                    placeholder="e.g., Uttar Pradesh"
                    className="sais-input"
                  />
                </div>
                <div>
                  <label htmlFor="prof-district" className="block text-xs font-medium text-zinc-400 mb-1.5">
                    Primary District
                  </label>
                  <input
                    id="prof-district"
                    type="text"
                    value={primaryDistrict}
                    onChange={(e) => setPrimaryDistrict(e.target.value)}
                    placeholder="e.g., Lucknow"
                    className="sais-input"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label htmlFor="prof-units" className="block text-xs font-medium text-zinc-400 mb-1.5">
                    Preferred Units
                  </label>
                  <select
                    id="prof-units"
                    value={preferredUnits}
                    onChange={(e) =>
                      setPreferredUnits(e.target.value as 'metric' | 'imperial')
                    }
                    className="sais-input"
                  >
                    <option value="metric">Metric (Hectares, °C, mm)</option>
                    <option value="imperial">Imperial (Acres, °F, in)</option>
                  </select>
                </div>
                <div>
                  <label htmlFor="prof-exp" className="block text-xs font-medium text-zinc-400 mb-1.5">
                    Farming Experience (Years)
                  </label>
                  <input
                    id="prof-exp"
                    type="number"
                    min={0}
                    max={90}
                    value={experienceYears}
                    onChange={(e) => setExperienceYears(e.target.value)}
                    placeholder="e.g., 10"
                    className="sais-input"
                  />
                </div>
              </div>

              <div>
                <label htmlFor="prof-bio" className="block text-xs font-medium text-zinc-400 mb-1.5">
                  Notes / Bio
                </label>
                <textarea
                  id="prof-bio"
                  rows={3}
                  value={bio}
                  onChange={(e) => setBio(e.target.value)}
                  placeholder="Primary crops, soil focus, or seasonal goals..."
                  className="sais-input resize-none"
                />
              </div>

              <div className="flex justify-end pt-2">
                <Button type="submit" variant="primary" disabled={saving}>
                  {saving ? (
                    <>
                      <Loader2 className="h-4 w-4 animate-spin" />
                      Saving...
                    </>
                  ) : (
                    <>
                      <Save className="h-4 w-4" />
                      Save Changes
                    </>
                  )}
                </Button>
              </div>
            </form>
          </GlassCard>
        </div>
      </PageTransition>
    </DashboardLayout>
  );
};
