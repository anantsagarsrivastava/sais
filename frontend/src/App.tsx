import React, { Suspense, lazy } from 'react';
import { BrowserRouter, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import { AuthProvider } from '@/context/AuthContext';
import { ProtectedRoute } from '@/components/auth/ProtectedRoute';

const LandingPage = lazy(() =>
  import('@/pages/LandingPage').then((m) => ({ default: m.LandingPage }))
);
const LoginPage = lazy(() =>
  import('@/pages/auth/LoginPage').then((m) => ({ default: m.LoginPage }))
);
const RegisterPage = lazy(() =>
  import('@/pages/auth/RegisterPage').then((m) => ({ default: m.RegisterPage }))
);
const ForgotPasswordPage = lazy(() =>
  import('@/pages/auth/ForgotPasswordPage').then((m) => ({ default: m.ForgotPasswordPage }))
);
const ResetPasswordPage = lazy(() =>
  import('@/pages/auth/ResetPasswordPage').then((m) => ({ default: m.ResetPasswordPage }))
);
const DashboardPage = lazy(() =>
  import('@/pages/dashboard/DashboardPage').then((m) => ({ default: m.DashboardPage }))
);
const FarmsPage = lazy(() =>
  import('@/pages/dashboard/FarmsPage').then((m) => ({ default: m.FarmsPage }))
);
const PredictionHistoryPage = lazy(() =>
  import('@/pages/dashboard/PredictionHistoryPage').then((m) => ({
    default: m.PredictionHistoryPage,
  }))
);
const ProfilePage = lazy(() =>
  import('@/pages/dashboard/ProfilePage').then((m) => ({ default: m.ProfilePage }))
);
const CropRecommendationPage = lazy(() =>
  import('@/pages/dashboard/CropRecommendationPage').then((m) => ({
    default: m.CropRecommendationPage,
  }))
);
const WeatherRiskPage = lazy(() =>
  import('@/pages/dashboard/WeatherRiskPage').then((m) => ({ default: m.WeatherRiskPage }))
);
const MarketIntelligencePage = lazy(() =>
  import('@/pages/dashboard/MarketIntelligencePage').then((m) => ({
    default: m.MarketIntelligencePage,
  }))
);
const HarvestPredictionPage = lazy(() =>
  import('@/pages/dashboard/HarvestPredictionPage').then((m) => ({
    default: m.HarvestPredictionPage,
  }))
);
const LeafDiseasePage = lazy(() =>
  import('@/pages/dashboard/LeafDiseasePage').then((m) => ({ default: m.LeafDiseasePage }))
);

const RouteFallback: React.FC = () => (
  <div className="min-h-screen bg-[#09090B] flex items-center justify-center">
    <div className="h-7 w-7 rounded-full border-2 border-white/15 border-t-emerald-400 animate-spin" />
  </div>
);

const AnimatedRoutes: React.FC = () => {
  const location = useLocation();

  return (
    <Suspense fallback={<RouteFallback />}>
      <AnimatePresence mode="wait">
        <Routes location={location} key={location.pathname}>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />
          <Route path="/reset-password" element={<ResetPasswordPage />} />

          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <DashboardPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/farms"
            element={
              <ProtectedRoute>
                <FarmsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/history"
            element={
              <ProtectedRoute>
                <PredictionHistoryPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/settings"
            element={
              <ProtectedRoute>
                <ProfilePage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/profile"
            element={
              <ProtectedRoute>
                <ProfilePage />
              </ProtectedRoute>
            }
          />

          {/* Phase 6 Active Module + Phases 7–10 Module Routes */}
          <Route
            path="/crop-recommendation"
            element={
              <ProtectedRoute>
                <CropRecommendationPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/weather-risk"
            element={
              <ProtectedRoute>
                <WeatherRiskPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/market"
            element={
              <ProtectedRoute>
                <MarketIntelligencePage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/harvest"
            element={
              <ProtectedRoute>
                <HarvestPredictionPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/leaf-disease"
            element={
              <ProtectedRoute>
                <LeafDiseasePage />
              </ProtectedRoute>
            }
          />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AnimatePresence>
    </Suspense>
  );
};

export const App: React.FC = () => {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AnimatedRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
};

export default App;
