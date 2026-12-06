import React, { useCallback, useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Plus,
  MapPin,
  Pencil,
  Trash2,
  FlaskConical,
  RefreshCw,
  Loader2,
  AlertCircle,
  Sprout,
  Thermometer,
  Droplets,
  Wind,
  History,
  CheckCircle2,
} from 'lucide-react';
import { DashboardLayout } from '@/components/layout/DashboardLayout';
import { GlassCard } from '@/components/ui/GlassCard';
import { Button } from '@/components/ui/Button';
import { Modal } from '@/components/ui/Modal';
import { Skeleton } from '@/components/ui/Skeleton';
import { PageTransition } from '@/components/ui/PageTransition';
import { farmService } from '@/services/farmService';
import { ApiRequestError } from '@/services/api';
import type { Farm } from '@/types/farm';

interface FarmFormState {
  farm_name: string;
  location: string;
  state: string;
  district: string;
  farm_area_hectares: string;
  soil_type: string;
  irrigation_availability: string;
  current_crop: string;
  previous_crop: string;
  sowing_date: string;
  growing_season: string;
  soil_ph: string;
  nitrogen: string;
  phosphorus: string;
  potassium: string;
}

const emptyFarmForm: FarmFormState = {
  farm_name: '',
  location: '',
  state: '',
  district: '',
  farm_area_hectares: '',
  soil_type: '',
  irrigation_availability: '',
  current_crop: '',
  previous_crop: '',
  sowing_date: '',
  growing_season: '',
  soil_ph: '',
  nitrogen: '',
  phosphorus: '',
  potassium: '',
};

const toNum = (val: string): number | null => {
  const trimmed = val.trim();
  if (!trimmed) return null;
  const parsed = Number(trimmed);
  return Number.isNaN(parsed) ? null : parsed;
};

export const FarmsPage: React.FC = () => {
  const navigate = useNavigate();
  const [farms, setFarms] = useState<Farm[]>([]);
  const [selectedFarmId, setSelectedFarmId] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [toast, setToast] = useState<string | null>(null);

  // Modals
  const [farmModalOpen, setFarmModalOpen] = useState(false);
  const [editingFarm, setEditingFarm] = useState<Farm | null>(null);
  const [farmForm, setFarmForm] = useState<FarmFormState>(emptyFarmForm);
  const [savingFarm, setSavingFarm] = useState(false);

  const [soilModalFarm, setSoilModalFarm] = useState<Farm | null>(null);
  const [soilForm, setSoilForm] = useState({
    soil_ph: '',
    nitrogen: '',
    phosphorus: '',
    potassium: '',
    organic_carbon: '',
  });
  const [savingSoil, setSavingSoil] = useState(false);

  const [historyModalFarm, setHistoryModalFarm] = useState<Farm | null>(null);
  const [historyForm, setHistoryForm] = useState({
    crop_name: '',
    season: '',
    sowing_date: '',
    harvest_date: '',
    actual_yield_kg_per_ha: '',
    notes: '',
  });
  const [savingHistory, setSavingHistory] = useState(false);

  const [deleteTarget, setDeleteTarget] = useState<Farm | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [syncingWeatherId, setSyncingWeatherId] = useState<string | null>(null);

  const loadFarms = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const list = await farmService.listFarms();
      setFarms(list);
      setSelectedFarmId((prev) =>
        prev && list.some((f) => f.id === prev) ? prev : list[0]?.id ?? null
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load farms.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadFarms();
  }, [loadFarms]);

  const selectedFarm = farms.find((f) => f.id === selectedFarmId) || null;

  const openAddFarm = () => {
    setEditingFarm(null);
    setFarmForm(emptyFarmForm);
    setFarmModalOpen(true);
  };

  const openEditFarm = (farm: Farm) => {
    setEditingFarm(farm);
    setFarmForm({
      farm_name: farm.farm_name,
      location: farm.location,
      state: farm.state,
      district: farm.district,
      farm_area_hectares: String(farm.farm_area_hectares),
      soil_type: farm.soil_type || '',
      irrigation_availability: farm.irrigation_availability || '',
      current_crop: farm.current_crop || '',
      previous_crop: farm.previous_crop || '',
      sowing_date: farm.sowing_date || '',
      growing_season: farm.growing_season || '',
      soil_ph: farm.soil_info?.soil_ph != null ? String(farm.soil_info.soil_ph) : '',
      nitrogen: farm.soil_info?.nitrogen != null ? String(farm.soil_info.nitrogen) : '',
      phosphorus: farm.soil_info?.phosphorus != null ? String(farm.soil_info.phosphorus) : '',
      potassium: farm.soil_info?.potassium != null ? String(farm.soil_info.potassium) : '',
    });
    setFarmModalOpen(true);
  };

  const handleSaveFarm = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setToast(null);
    const area = Number(farmForm.farm_area_hectares);
    if (!area || area <= 0) {
      setError('Farm area must be greater than 0 hectares.');
      return;
    }

    setSavingFarm(true);
    try {
      if (editingFarm) {
        const updated = await farmService.updateFarm(editingFarm.id, {
          farm_name: farmForm.farm_name.trim(),
          location: farmForm.location.trim(),
          state: farmForm.state.trim(),
          district: farmForm.district.trim(),
          farm_area_hectares: area,
          soil_type: farmForm.soil_type.trim() || null,
          irrigation_availability: farmForm.irrigation_availability.trim() || null,
          current_crop: farmForm.current_crop.trim() || null,
          previous_crop: farmForm.previous_crop.trim() || null,
          sowing_date: farmForm.sowing_date || null,
          growing_season: farmForm.growing_season.trim() || null,
        });
        setFarms((prev) => prev.map((f) => (f.id === updated.id ? updated : f)));
        setToast(`Updated ${updated.farm_name}.`);
      } else {
        const created = await farmService.createFarm({
          farm_name: farmForm.farm_name.trim(),
          location: farmForm.location.trim(),
          state: farmForm.state.trim(),
          district: farmForm.district.trim(),
          farm_area_hectares: area,
          soil_type: farmForm.soil_type.trim() || null,
          irrigation_availability: farmForm.irrigation_availability.trim() || null,
          current_crop: farmForm.current_crop.trim() || null,
          previous_crop: farmForm.previous_crop.trim() || null,
          sowing_date: farmForm.sowing_date || null,
          growing_season: farmForm.growing_season.trim() || null,
          soil_ph: toNum(farmForm.soil_ph),
          nitrogen: toNum(farmForm.nitrogen),
          phosphorus: toNum(farmForm.phosphorus),
          potassium: toNum(farmForm.potassium),
          auto_fetch_weather: true,
        });
        setFarms((prev) => [created, ...prev]);
        setSelectedFarmId(created.id);
        setToast(`Added ${created.farm_name} and checked Open-Meteo weather.`);
      }
      setFarmModalOpen(false);
    } catch (err) {
      setError(err instanceof ApiRequestError ? err.message : 'Unable to save farm.');
    } finally {
      setSavingFarm(false);
    }
  };

  const openSoilModal = (farm: Farm) => {
    setSoilModalFarm(farm);
    setSoilForm({
      soil_ph: farm.soil_info?.soil_ph != null ? String(farm.soil_info.soil_ph) : '',
      nitrogen: farm.soil_info?.nitrogen != null ? String(farm.soil_info.nitrogen) : '',
      phosphorus: farm.soil_info?.phosphorus != null ? String(farm.soil_info.phosphorus) : '',
      potassium: farm.soil_info?.potassium != null ? String(farm.soil_info.potassium) : '',
      organic_carbon:
        farm.soil_info?.organic_carbon != null ? String(farm.soil_info.organic_carbon) : '',
    });
  };

  const handleSaveSoil = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!soilModalFarm) return;
    setSavingSoil(true);
    setError(null);
    try {
      const soil = await farmService.updateSoil(soilModalFarm.id, {
        soil_ph: toNum(soilForm.soil_ph),
        nitrogen: toNum(soilForm.nitrogen),
        phosphorus: toNum(soilForm.phosphorus),
        potassium: toNum(soilForm.potassium),
        organic_carbon: toNum(soilForm.organic_carbon),
      });
      setFarms((prev) =>
        prev.map((f) => (f.id === soilModalFarm.id ? { ...f, soil_info: soil } : f))
      );
      setToast(`Updated soil measurements for ${soilModalFarm.farm_name}.`);
      setSoilModalFarm(null);
    } catch (err) {
      setError(err instanceof ApiRequestError ? err.message : 'Unable to update soil.');
    } finally {
      setSavingSoil(false);
    }
  };

  const handleSaveHistory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!historyModalFarm) return;
    setSavingHistory(true);
    setError(null);
    try {
      const record = await farmService.addCropHistory(historyModalFarm.id, {
        crop_name: historyForm.crop_name.trim(),
        season: historyForm.season.trim() || null,
        sowing_date: historyForm.sowing_date || null,
        harvest_date: historyForm.harvest_date || null,
        actual_yield_kg_per_ha: toNum(historyForm.actual_yield_kg_per_ha),
        notes: historyForm.notes.trim() || null,
      });
      setFarms((prev) =>
        prev.map((f) =>
          f.id === historyModalFarm.id
            ? { ...f, crop_history: [record, ...f.crop_history] }
            : f
        )
      );
      setToast(`Logged ${record.crop_name} history.`);
      setHistoryModalFarm(null);
      setHistoryForm({
        crop_name: '',
        season: '',
        sowing_date: '',
        harvest_date: '',
        actual_yield_kg_per_ha: '',
        notes: '',
      });
    } catch (err) {
      setError(err instanceof ApiRequestError ? err.message : 'Unable to add crop history.');
    } finally {
      setSavingHistory(false);
    }
  };

  const handleSyncWeather = async (farm: Farm) => {
    setSyncingWeatherId(farm.id);
    setError(null);
    setToast(null);
    try {
      const snapshot = await farmService.syncWeather(farm.id);
      setFarms((prev) =>
        prev.map((f) => (f.id === farm.id ? { ...f, latest_weather: snapshot } : f))
      );
      setToast(`Synced live Open-Meteo weather for ${farm.farm_name}.`);
    } catch (err) {
      setError(err instanceof ApiRequestError ? err.message : 'Weather sync failed.');
    } finally {
      setSyncingWeatherId(null);
    }
  };

  const handleConfirmDelete = async () => {
    if (!deleteTarget) return;
    setDeleting(true);
    setError(null);
    try {
      await farmService.deleteFarm(deleteTarget.id);
      const remaining = farms.filter((f) => f.id !== deleteTarget.id);
      setFarms(remaining);
      if (selectedFarmId === deleteTarget.id) {
        setSelectedFarmId(remaining[0]?.id ?? null);
      }
      setToast(`Deleted ${deleteTarget.farm_name}.`);
      setDeleteTarget(null);
    } catch (err) {
      setError(err instanceof ApiRequestError ? err.message : 'Unable to delete farm.');
    } finally {
      setDeleting(false);
    }
  };

  return (
    <DashboardLayout>
      <PageTransition>
        <div className="space-y-6">
          {/* Header */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-5 border-b border-white/[0.08]">
            <div>
              <p className="text-xs font-mono uppercase tracking-[0.16em] text-zinc-500">
                Module 1 — Farm &amp; Soil Registry
              </p>
              <h1 className="mt-1 font-display text-2xl sm:text-3xl font-bold text-zinc-50">
                My Farms
              </h1>
            </div>
            <Button variant="primary" size="sm" onClick={openAddFarm}>
              <Plus className="h-4 w-4" />
              Add Farm
            </Button>
          </div>

          {error && (
            <div className="flex items-start gap-2.5 rounded-xl bg-red-500/10 border border-red-500/25 p-3.5 text-xs text-red-200">
              <AlertCircle className="h-4 w-4 text-red-400 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          {toast && (
            <div className="flex items-start gap-2.5 rounded-xl bg-white/[0.04] border border-white/15 p-3.5 text-xs text-zinc-200">
              <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
              <span>{toast}</span>
            </div>
          )}

          {loading ? (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
              <Skeleton className="h-72 lg:col-span-4" />
              <Skeleton className="h-72 lg:col-span-8" />
            </div>
          ) : farms.length === 0 ? (
            <GlassCard className="p-10 text-center space-y-4">
              <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl bg-white/[0.04] border border-white/10 text-zinc-300">
                <Sprout className="h-5 w-5" />
              </div>
              <div className="space-y-1.5">
                <h2 className="font-display text-xl font-semibold text-zinc-100">
                  No farms registered yet
                </h2>
                <p className="text-sm text-zinc-400 max-w-md mx-auto">
                  Create your first farm profile with location, acreage, and soil NPK/pH values.
                  SAIS will automatically retrieve live Open-Meteo weather for your location.
                </p>
              </div>
              <Button variant="primary" onClick={openAddFarm}>
                <Plus className="h-4 w-4" />
                Add Your First Farm
              </Button>
            </GlassCard>
          ) : (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
              {/* Left Farm List */}
              <div className="lg:col-span-4 space-y-3">
                {farms.map((farm) => {
                  const active = farm.id === selectedFarm?.id;
                  return (
                    <GlassCard
                      key={farm.id}
                      onClick={() => setSelectedFarmId(farm.id)}
                      className={`p-4 cursor-pointer transition-colors ${
                        active
                          ? 'border-white/30 bg-white/[0.06]'
                          : 'hover:border-white/15'
                      }`}
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <h3 className="font-display text-base font-semibold text-zinc-100">
                            {farm.farm_name}
                          </h3>
                          <p className="mt-1 inline-flex items-center gap-1 text-xs text-zinc-400">
                            <MapPin className="h-3 w-3" />
                            {farm.district}, {farm.state}
                          </p>
                        </div>
                        <span className="rounded-md bg-white/[0.05] border border-white/10 px-2 py-0.5 text-[11px] font-mono text-zinc-300">
                          {farm.farm_area_hectares} ha
                        </span>
                      </div>
                      <div className="mt-3 flex items-center justify-between text-xs text-zinc-500">
                        <span>Crop: {farm.current_crop || 'Not set'}</span>
                        <span>{farm.soil_type || 'Soil unset'}</span>
                      </div>
                    </GlassCard>
                  );
                })}
              </div>

              {/* Right Selected Farm Detail */}
              {selectedFarm && (
                <div className="lg:col-span-8 space-y-5">
                  <GlassCard className="p-6 space-y-5">
                    <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 pb-4 border-b border-white/[0.08]">
                      <div>
                        <h2 className="font-display text-xl font-bold text-zinc-50">
                          {selectedFarm.farm_name}
                        </h2>
                        <p className="mt-1 text-xs text-zinc-400">
                          {selectedFarm.location} &bull; {selectedFarm.district},{' '}
                          {selectedFarm.state}
                        </p>
                      </div>
                      <div className="flex flex-wrap gap-2">
                        <Button
                          variant="secondary"
                          size="sm"
                          onClick={() => handleSyncWeather(selectedFarm)}
                          disabled={syncingWeatherId === selectedFarm.id}
                        >
                          {syncingWeatherId === selectedFarm.id ? (
                            <Loader2 className="h-3.5 w-3.5 animate-spin" />
                          ) : (
                            <RefreshCw className="h-3.5 w-3.5" />
                          )}
                          Sync Weather
                        </Button>
                        <Button
                          variant="secondary"
                          size="sm"
                          onClick={() => openEditFarm(selectedFarm)}
                        >
                          <Pencil className="h-3.5 w-3.5" />
                          Edit
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => setDeleteTarget(selectedFarm)}
                          className="text-red-300 hover:bg-red-500/10"
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                          Delete
                        </Button>
                      </div>
                    </div>

                    {/* Cross-Module Deep Links */}
                    <div className="rounded-xl bg-obsidian-950/60 border border-white/[0.08] p-3.5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                      <span className="text-[11px] font-mono uppercase tracking-[0.12em] text-zinc-400">
                        Run Intelligence for This Farm
                      </span>
                      <div className="flex flex-wrap gap-2">
                        <Button
                          type="button"
                          variant="secondary"
                          size="sm"
                          onClick={() =>
                            navigate(`/crop-recommendation?farmId=${selectedFarm.id}`)
                          }
                        >
                          Crop Recommendation
                        </Button>
                        <Button
                          type="button"
                          variant="secondary"
                          size="sm"
                          onClick={() => navigate(`/weather-risk?farmId=${selectedFarm.id}`)}
                        >
                          Weather &amp; Risk
                        </Button>
                        <Button
                          type="button"
                          variant="secondary"
                          size="sm"
                          onClick={() => navigate(`/harvest?farmId=${selectedFarm.id}`)}
                        >
                          Harvest Prediction
                        </Button>
                        <Button
                          type="button"
                          variant="secondary"
                          size="sm"
                          onClick={() => navigate(`/leaf-disease?farmId=${selectedFarm.id}`)}
                        >
                          Leaf Disease
                        </Button>
                      </div>
                    </div>

                    {/* Farm Metadata Grid */}
                    <div className="grid grid-cols-2 sm:grid-cols-3 gap-4 text-xs">
                      <div>
                        <p className="text-zinc-500">Area</p>
                        <p className="mt-1 font-medium text-zinc-100">
                          {selectedFarm.farm_area_hectares} ha
                        </p>
                      </div>
                      <div>
                        <p className="text-zinc-500">Current Crop</p>
                        <p className="mt-1 font-medium text-zinc-100">
                          {selectedFarm.current_crop || 'Not set'}
                        </p>
                      </div>
                      <div>
                        <p className="text-zinc-500">Previous Crop</p>
                        <p className="mt-1 font-medium text-zinc-100">
                          {selectedFarm.previous_crop || 'Not set'}
                        </p>
                      </div>
                      <div>
                        <p className="text-zinc-500">Soil Type</p>
                        <p className="mt-1 font-medium text-zinc-100">
                          {selectedFarm.soil_type || 'Not set'}
                        </p>
                      </div>
                      <div>
                        <p className="text-zinc-500">Irrigation</p>
                        <p className="mt-1 font-medium text-zinc-100">
                          {selectedFarm.irrigation_availability || 'Not set'}
                        </p>
                      </div>
                      <div>
                        <p className="text-zinc-500">Season / Sowing</p>
                        <p className="mt-1 font-medium text-zinc-100">
                          {selectedFarm.growing_season || '—'}{' '}
                          {selectedFarm.sowing_date ? `(${selectedFarm.sowing_date})` : ''}
                        </p>
                      </div>
                    </div>

                    {/* Live Weather Snapshot */}
                    <div className="rounded-xl bg-obsidian-950/70 border border-white/[0.08] p-4">
                      <div className="flex items-center justify-between mb-3">
                        <p className="text-xs font-mono uppercase tracking-wider text-zinc-400">
                          Location Weather (Open-Meteo)
                        </p>
                        {selectedFarm.latitude !== null && selectedFarm.longitude !== null && (
                          <span className="text-[11px] font-mono text-zinc-500">
                            {selectedFarm.latitude.toFixed(2)}, {selectedFarm.longitude.toFixed(2)}
                          </span>
                        )}
                      </div>
                      {selectedFarm.latest_weather ? (
                        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                          <div className="flex items-center gap-2">
                            <Thermometer className="h-4 w-4 text-emerald-400" />
                            <span>{selectedFarm.latest_weather.temperature_c.toFixed(1)}°C</span>
                          </div>
                          <div className="flex items-center gap-2">
                            <Droplets className="h-4 w-4 text-emerald-400" />
                            <span>{selectedFarm.latest_weather.humidity_pct.toFixed(0)}% RH</span>
                          </div>
                          <div className="flex items-center gap-2">
                            <Sprout className="h-4 w-4 text-zinc-400" />
                            <span>{selectedFarm.latest_weather.rainfall_mm.toFixed(1)} mm</span>
                          </div>
                          <div className="flex items-center gap-2">
                            <Wind className="h-4 w-4 text-zinc-400" />
                            <span>{selectedFarm.latest_weather.wind_speed_kmh.toFixed(1)} km/h</span>
                          </div>
                        </div>
                      ) : (
                        <p className="text-xs text-zinc-500">
                          Weather has not been synced yet. Click &ldquo;Sync Weather&rdquo; above.
                        </p>
                      )}
                    </div>

                    {/* Soil Information */}
                    <div className="rounded-xl bg-obsidian-950/70 border border-white/[0.08] p-4 space-y-3">
                      <div className="flex items-center justify-between">
                        <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 flex items-center gap-2">
                          <FlaskConical className="h-3.5 w-3.5" />
                          Soil Information
                        </p>
                        <Button
                          variant="secondary"
                          size="sm"
                          onClick={() => openSoilModal(selectedFarm)}
                        >
                          Update Soil
                        </Button>
                      </div>
                      {selectedFarm.soil_info ? (
                        <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 text-xs">
                          <div>
                            <p className="text-zinc-500">pH</p>
                            <p className="font-mono text-zinc-100 mt-0.5">
                              {selectedFarm.soil_info.soil_ph ?? '—'}
                            </p>
                          </div>
                          <div>
                            <p className="text-zinc-500">Nitrogen (N)</p>
                            <p className="font-mono text-zinc-100 mt-0.5">
                              {selectedFarm.soil_info.nitrogen ?? '—'}
                            </p>
                          </div>
                          <div>
                            <p className="text-zinc-500">Phosphorus (P)</p>
                            <p className="font-mono text-zinc-100 mt-0.5">
                              {selectedFarm.soil_info.phosphorus ?? '—'}
                            </p>
                          </div>
                          <div>
                            <p className="text-zinc-500">Potassium (K)</p>
                            <p className="font-mono text-zinc-100 mt-0.5">
                              {selectedFarm.soil_info.potassium ?? '—'}
                            </p>
                          </div>
                          <div>
                            <p className="text-zinc-500">Org. Carbon</p>
                            <p className="font-mono text-zinc-100 mt-0.5">
                              {selectedFarm.soil_info.organic_carbon ?? '—'}
                            </p>
                          </div>
                        </div>
                      ) : (
                        <p className="text-xs text-zinc-500">
                          No soil NPK or pH values recorded yet.
                        </p>
                      )}
                    </div>

                    {/* Crop History */}
                    <div className="space-y-3">
                      <div className="flex items-center justify-between">
                        <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 flex items-center gap-2">
                          <History className="h-3.5 w-3.5" />
                          Crop History
                        </p>
                        <Button
                          variant="secondary"
                          size="sm"
                          onClick={() => setHistoryModalFarm(selectedFarm)}
                        >
                          <Plus className="h-3.5 w-3.5" />
                          Log Season
                        </Button>
                      </div>
                      {selectedFarm.crop_history.length === 0 ? (
                        <p className="text-xs text-zinc-500">
                          No historical seasons recorded for this farm.
                        </p>
                      ) : (
                        <div className="space-y-2">
                          {selectedFarm.crop_history.map((item) => (
                            <div
                              key={item.id}
                              className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 rounded-xl bg-white/[0.02] border border-white/[0.06] px-4 py-3 text-xs"
                            >
                              <div>
                                <p className="font-medium text-zinc-100">
                                  {item.crop_name}{' '}
                                  {item.season ? `(${item.season})` : ''}
                                </p>
                                {item.notes && (
                                  <p className="text-zinc-500 mt-0.5">{item.notes}</p>
                                )}
                              </div>
                              <div className="text-zinc-400 font-mono">
                                {item.actual_yield_kg_per_ha != null
                                  ? `${item.actual_yield_kg_per_ha} kg/ha`
                                  : 'Yield not logged'}
                              </div>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  </GlassCard>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Add / Edit Farm Modal */}
        <Modal
          isOpen={farmModalOpen}
          onClose={() => setFarmModalOpen(false)}
          title={editingFarm ? `Edit ${editingFarm.farm_name}` : 'Add New Farm'}
        >
          <form onSubmit={handleSaveFarm} className="space-y-3.5 max-h-[72vh] overflow-y-auto pr-1">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Farm Name *</label>
                <input
                  required
                  value={farmForm.farm_name}
                  onChange={(e) => setFarmForm({ ...farmForm, farm_name: e.target.value })}
                  placeholder="e.g., Green Valley Plot"
                  className="sais-input"
                />
              </div>
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Area (Hectares) *</label>
                <input
                  type="number"
                  step="0.01"
                  min="0.01"
                  required
                  value={farmForm.farm_area_hectares}
                  onChange={(e) =>
                    setFarmForm({ ...farmForm, farm_area_hectares: e.target.value })
                  }
                  placeholder="e.g., 2.5"
                  className="sais-input"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Location / Town *</label>
                <input
                  required
                  value={farmForm.location}
                  onChange={(e) => setFarmForm({ ...farmForm, location: e.target.value })}
                  placeholder="e.g., Lucknow"
                  className="sais-input"
                />
              </div>
              <div>
                <label className="block text-xs text-zinc-400 mb-1">District *</label>
                <input
                  required
                  value={farmForm.district}
                  onChange={(e) => setFarmForm({ ...farmForm, district: e.target.value })}
                  placeholder="e.g., Lucknow"
                  className="sais-input"
                />
              </div>
              <div>
                <label className="block text-xs text-zinc-400 mb-1">State *</label>
                <input
                  required
                  value={farmForm.state}
                  onChange={(e) => setFarmForm({ ...farmForm, state: e.target.value })}
                  placeholder="e.g., Uttar Pradesh"
                  className="sais-input"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Soil Type</label>
                <input
                  value={farmForm.soil_type}
                  onChange={(e) => setFarmForm({ ...farmForm, soil_type: e.target.value })}
                  placeholder="Alluvial, Loamy, Clay..."
                  className="sais-input"
                />
              </div>
              <div>
                <label className="block text-xs text-zinc-400 mb-1">
                  Irrigation Availability
                </label>
                <input
                  value={farmForm.irrigation_availability}
                  onChange={(e) =>
                    setFarmForm({ ...farmForm, irrigation_availability: e.target.value })
                  }
                  placeholder="Drip, Canal, Rainfed..."
                  className="sais-input"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Current Crop</label>
                <input
                  value={farmForm.current_crop}
                  onChange={(e) => setFarmForm({ ...farmForm, current_crop: e.target.value })}
                  placeholder="e.g., Wheat, Rice, Tomato"
                  className="sais-input"
                />
              </div>
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Previous Crop</label>
                <input
                  value={farmForm.previous_crop}
                  onChange={(e) => setFarmForm({ ...farmForm, previous_crop: e.target.value })}
                  placeholder="e.g., Soybean"
                  className="sais-input"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Sowing Date</label>
                <input
                  type="date"
                  value={farmForm.sowing_date}
                  onChange={(e) => setFarmForm({ ...farmForm, sowing_date: e.target.value })}
                  className="sais-input"
                />
              </div>
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Growing Season</label>
                <input
                  value={farmForm.growing_season}
                  onChange={(e) =>
                    setFarmForm({ ...farmForm, growing_season: e.target.value })
                  }
                  placeholder="Kharif, Rabi, Zaid..."
                  className="sais-input"
                />
              </div>
            </div>

            {!editingFarm && (
              <div className="pt-2 border-t border-white/[0.08] space-y-2">
                <p className="text-xs font-medium text-zinc-300">
                  Initial Soil Metrics (Optional)
                </p>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
                  <input
                    type="number"
                    step="0.1"
                    min="0"
                    max="14"
                    value={farmForm.soil_ph}
                    onChange={(e) => setFarmForm({ ...farmForm, soil_ph: e.target.value })}
                    placeholder="pH"
                    className="sais-input"
                  />
                  <input
                    type="number"
                    step="0.1"
                    min="0"
                    value={farmForm.nitrogen}
                    onChange={(e) => setFarmForm({ ...farmForm, nitrogen: e.target.value })}
                    placeholder="N (kg/ha)"
                    className="sais-input"
                  />
                  <input
                    type="number"
                    step="0.1"
                    min="0"
                    value={farmForm.phosphorus}
                    onChange={(e) => setFarmForm({ ...farmForm, phosphorus: e.target.value })}
                    placeholder="P (kg/ha)"
                    className="sais-input"
                  />
                  <input
                    type="number"
                    step="0.1"
                    min="0"
                    value={farmForm.potassium}
                    onChange={(e) => setFarmForm({ ...farmForm, potassium: e.target.value })}
                    placeholder="K (kg/ha)"
                    className="sais-input"
                  />
                </div>
              </div>
            )}

            <div className="flex justify-end gap-2.5 pt-3">
              <Button
                type="button"
                variant="ghost"
                onClick={() => setFarmModalOpen(false)}
              >
                Cancel
              </Button>
              <Button type="submit" variant="primary" disabled={savingFarm}>
                {savingFarm && <Loader2 className="h-4 w-4 animate-spin" />}
                {editingFarm ? 'Save Farm' : 'Create Farm'}
              </Button>
            </div>
          </form>
        </Modal>

        {/* Soil Update Modal */}
        <Modal
          isOpen={Boolean(soilModalFarm)}
          onClose={() => setSoilModalFarm(null)}
          title={`Update Soil — ${soilModalFarm?.farm_name || ''}`}
        >
          <form onSubmit={handleSaveSoil} className="space-y-3.5">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Soil pH (0–14)</label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  max="14"
                  value={soilForm.soil_ph}
                  onChange={(e) => setSoilForm({ ...soilForm, soil_ph: e.target.value })}
                  className="sais-input"
                />
              </div>
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Organic Carbon (%)</label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  max="100"
                  value={soilForm.organic_carbon}
                  onChange={(e) =>
                    setSoilForm({ ...soilForm, organic_carbon: e.target.value })
                  }
                  className="sais-input"
                />
              </div>
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Nitrogen (N)</label>
                <input
                  type="number"
                  step="0.1"
                  min="0"
                  value={soilForm.nitrogen}
                  onChange={(e) => setSoilForm({ ...soilForm, nitrogen: e.target.value })}
                  className="sais-input"
                />
              </div>
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Phosphorus (P)</label>
                <input
                  type="number"
                  step="0.1"
                  min="0"
                  value={soilForm.phosphorus}
                  onChange={(e) => setSoilForm({ ...soilForm, phosphorus: e.target.value })}
                  className="sais-input"
                />
              </div>
              <div className="col-span-2">
                <label className="block text-xs text-zinc-400 mb-1">Potassium (K)</label>
                <input
                  type="number"
                  step="0.1"
                  min="0"
                  value={soilForm.potassium}
                  onChange={(e) => setSoilForm({ ...soilForm, potassium: e.target.value })}
                  className="sais-input"
                />
              </div>
            </div>
            <div className="flex justify-end gap-2.5 pt-2">
              <Button type="button" variant="ghost" onClick={() => setSoilModalFarm(null)}>
                Cancel
              </Button>
              <Button type="submit" variant="primary" disabled={savingSoil}>
                {savingSoil && <Loader2 className="h-4 w-4 animate-spin" />}
                Save Soil Metrics
              </Button>
            </div>
          </form>
        </Modal>

        {/* Add Crop History Modal */}
        <Modal
          isOpen={Boolean(historyModalFarm)}
          onClose={() => setHistoryModalFarm(null)}
          title={`Log Crop Season — ${historyModalFarm?.farm_name || ''}`}
        >
          <form onSubmit={handleSaveHistory} className="space-y-3.5">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Crop Name *</label>
                <input
                  required
                  value={historyForm.crop_name}
                  onChange={(e) =>
                    setHistoryForm({ ...historyForm, crop_name: e.target.value })
                  }
                  placeholder="e.g., Wheat"
                  className="sais-input"
                />
              </div>
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Season</label>
                <input
                  value={historyForm.season}
                  onChange={(e) =>
                    setHistoryForm({ ...historyForm, season: e.target.value })
                  }
                  placeholder="e.g., Rabi 2025"
                  className="sais-input"
                />
              </div>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Sowing Date</label>
                <input
                  type="date"
                  value={historyForm.sowing_date}
                  onChange={(e) =>
                    setHistoryForm({ ...historyForm, sowing_date: e.target.value })
                  }
                  className="sais-input"
                />
              </div>
              <div>
                <label className="block text-xs text-zinc-400 mb-1">Harvest Date</label>
                <input
                  type="date"
                  value={historyForm.harvest_date}
                  onChange={(e) =>
                    setHistoryForm({ ...historyForm, harvest_date: e.target.value })
                  }
                  className="sais-input"
                />
              </div>
            </div>
            <div>
              <label className="block text-xs text-zinc-400 mb-1">
                Actual Yield (kg / hectare)
              </label>
              <input
                type="number"
                step="0.1"
                min="0"
                value={historyForm.actual_yield_kg_per_ha}
                onChange={(e) =>
                  setHistoryForm({
                    ...historyForm,
                    actual_yield_kg_per_ha: e.target.value,
                  })
                }
                placeholder="e.g., 3250"
                className="sais-input"
              />
            </div>
            <div>
              <label className="block text-xs text-zinc-400 mb-1">Notes</label>
              <textarea
                rows={2}
                value={historyForm.notes}
                onChange={(e) => setHistoryForm({ ...historyForm, notes: e.target.value })}
                className="sais-input resize-none"
              />
            </div>
            <div className="flex justify-end gap-2.5 pt-2">
              <Button
                type="button"
                variant="ghost"
                onClick={() => setHistoryModalFarm(null)}
              >
                Cancel
              </Button>
              <Button type="submit" variant="primary" disabled={savingHistory}>
                {savingHistory && <Loader2 className="h-4 w-4 animate-spin" />}
                Save Record
              </Button>
            </div>
          </form>
        </Modal>

        {/* Delete Confirmation Modal */}
        <Modal
          isOpen={Boolean(deleteTarget)}
          onClose={() => setDeleteTarget(null)}
          title="Delete Farm Profile"
        >
          <div className="space-y-4 text-sm">
            <p className="text-zinc-300">
              Are you sure you want to delete{' '}
              <strong className="text-zinc-50">{deleteTarget?.farm_name}</strong>? This
              removes its soil logs, crop history, and cached weather snapshots.
            </p>
            <div className="flex justify-end gap-2.5">
              <Button variant="ghost" onClick={() => setDeleteTarget(null)}>
                Cancel
              </Button>
              <Button
                variant="secondary"
                disabled={deleting}
                onClick={handleConfirmDelete}
                className="border-red-500/40 text-red-200 hover:bg-red-500/15"
              >
                {deleting && <Loader2 className="h-4 w-4 animate-spin" />}
                Confirm Delete
              </Button>
            </div>
          </div>
        </Modal>
      </PageTransition>
    </DashboardLayout>
  );
};
