import React, { useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';
import {
  LayoutDashboard,
  MapPinned,
  Sprout,
  CloudLightning,
  LineChart,
  CalendarClock,
  ScanSearch,
  History,
  Settings,
  LogOut,
  Menu,
  X,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react';
import { Logo } from '@/components/ui/Logo';
import { useAuth } from '@/context/AuthContext';
import { cn } from '@/utils/cn';

interface DashboardLayoutProps {
  children: React.ReactNode;
}

const navItems = [
  { label: 'Dashboard', to: '/dashboard', icon: LayoutDashboard },
  { label: 'My Farm', to: '/farms', icon: MapPinned },
  { label: 'Crop Recommendation', to: '/crop-recommendation', icon: Sprout },
  { label: 'Weather & Risk Analysis', to: '/weather-risk', icon: CloudLightning },
  { label: 'Market Intelligence', to: '/market', icon: LineChart },
  { label: 'Harvest Prediction', to: '/harvest', icon: CalendarClock },
  { label: 'Leaf Disease Detection', to: '/leaf-disease', icon: ScanSearch },
  { label: 'Prediction History', to: '/history', icon: History },
  { label: 'Settings', to: '/settings', icon: Settings },
];

export const DashboardLayout: React.FC<DashboardLayoutProps> = ({ children }) => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  const renderNavLinks = (onItemClick?: () => void) => (
    <nav className="flex-1 space-y-1 px-3 py-4 overflow-y-auto" aria-label="Dashboard Navigation">
      {navItems.map((item) => {
        const Icon = item.icon;
        return (
          <NavLink
            key={item.to}
            to={item.to}
            onClick={onItemClick}
            className={({ isActive }) =>
              cn(
                'flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors',
                isActive
                  ? 'bg-white/10 text-zinc-50 border border-white/15'
                  : 'text-zinc-400 hover:text-zinc-100 hover:bg-white/[0.04] border border-transparent'
              )
            }
          >
            <Icon className="h-4 w-4 shrink-0" />
            {!collapsed && <span className="truncate">{item.label}</span>}
          </NavLink>
        );
      })}
    </nav>
  );

  return (
    <div className="min-h-screen bg-obsidian-950 text-zinc-50 flex">
      {/* Desktop Sidebar */}
      <motion.aside
        animate={{ width: collapsed ? 76 : 256 }}
        transition={{ duration: 0.22, ease: 'easeOut' }}
        className="hidden lg:flex flex-col sticky top-0 h-screen bg-obsidian-900 border-r border-white/[0.08] shrink-0"
      >
        <div className="flex items-center justify-between px-4 py-4 border-b border-white/[0.08]">
          <Link to="/" className="overflow-hidden">
            <Logo showSubtext={!collapsed} />
          </Link>
          <button
            type="button"
            onClick={() => setCollapsed((c) => !c)}
            aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            className="rounded-lg p-1.5 text-zinc-400 hover:text-zinc-100 hover:bg-white/5 transition-colors"
          >
            {collapsed ? (
              <ChevronRight className="h-4 w-4" />
            ) : (
              <ChevronLeft className="h-4 w-4" />
            )}
          </button>
        </div>

        {renderNavLinks()}

        {/* User Footer + Logout */}
        <div className="p-3 border-t border-white/[0.08] space-y-2">
          {!collapsed && user && (
            <div className="px-3 py-2 rounded-xl bg-white/[0.03] border border-white/[0.06]">
              <p className="text-xs font-medium text-zinc-200 truncate">{user.full_name}</p>
              <p className="text-[11px] text-zinc-500 truncate">{user.email}</p>
            </div>
          )}
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-zinc-400 hover:text-red-300 hover:bg-red-500/10 transition-colors cursor-pointer"
          >
            <LogOut className="h-4 w-4 shrink-0" />
            {!collapsed && <span>Logout</span>}
          </button>
        </div>
      </motion.aside>

      {/* Mobile Header + Main Workspace */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="lg:hidden glass-nav sticky top-0 z-30 flex items-center justify-between px-4 py-3">
          <Link to="/dashboard">
            <Logo />
          </Link>
          <button
            type="button"
            onClick={() => setMobileOpen(true)}
            aria-label="Open menu"
            className="rounded-lg p-2 text-zinc-200 hover:bg-white/5 border border-white/10"
          >
            <Menu className="h-5 w-5" />
          </button>
        </header>

        {/* Mobile Drawer */}
        <AnimatePresence>
          {mobileOpen && (
            <div className="fixed inset-0 z-50 lg:hidden flex">
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                onClick={() => setMobileOpen(false)}
                className="fixed inset-0 bg-black/75 backdrop-blur-sm"
              />
              <motion.aside
                initial={{ x: -280 }}
                animate={{ x: 0 }}
                exit={{ x: -280 }}
                transition={{ duration: 0.22, ease: 'easeOut' }}
                className="relative z-10 w-68 max-w-[82vw] h-full bg-obsidian-900 border-r border-white/10 flex flex-col"
              >
                <div className="flex items-center justify-between px-4 py-4 border-b border-white/[0.08]">
                  <Logo showSubtext />
                  <button
                    type="button"
                    onClick={() => setMobileOpen(false)}
                    aria-label="Close menu"
                    className="rounded-lg p-1.5 text-zinc-400 hover:text-zinc-100"
                  >
                    <X className="h-5 w-5" />
                  </button>
                </div>
                {renderNavLinks(() => setMobileOpen(false))}
                <div className="p-3 border-t border-white/[0.08]">
                  <button
                    type="button"
                    onClick={handleLogout}
                    className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-zinc-400 hover:text-red-300 hover:bg-red-500/10"
                  >
                    <LogOut className="h-4 w-4" />
                    <span>Logout</span>
                  </button>
                </div>
              </motion.aside>
            </div>
          )}
        </AnimatePresence>

        <main className="flex-1 px-4 py-6 sm:px-6 lg:px-8 max-w-7xl w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
};
