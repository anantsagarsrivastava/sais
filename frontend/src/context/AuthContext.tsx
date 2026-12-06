import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import {
  clearStoredTokens,
  getStoredTokens,
  saveStoredTokens,
} from '@/services/api';
import { authService } from '@/services/authService';
import type {
  LoginPayload,
  ProfileUpdatePayload,
  RegisterPayload,
  UserProfile,
} from '@/types/auth';

interface AuthContextValue {
  user: UserProfile | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (payload: LoginPayload) => Promise<UserProfile>;
  register: (payload: RegisterPayload) => Promise<UserProfile>;
  logout: () => Promise<void>;
  updateProfile: (payload: ProfileUpdatePayload) => Promise<UserProfile>;
  refreshProfile: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  const refreshProfile = useCallback(async () => {
    const { accessToken } = getStoredTokens();
    if (!accessToken) {
      setUser(null);
      setIsLoading(false);
      return;
    }

    try {
      const profile = await authService.getProfile();
      setUser(profile);
    } catch {
      clearStoredTokens();
      setUser(null);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    void refreshProfile();
  }, [refreshProfile]);

  const login = async (payload: LoginPayload): Promise<UserProfile> => {
    const result = await authService.login(payload);
    saveStoredTokens(result.access_token, result.refresh_token, payload.remember_me);
    setUser(result.user);
    return result.user;
  };

  const register = async (payload: RegisterPayload): Promise<UserProfile> => {
    const result = await authService.register(payload);
    saveStoredTokens(result.access_token, result.refresh_token, true);
    setUser(result.user);
    return result.user;
  };

  const logout = async (): Promise<void> => {
    try {
      const { accessToken } = getStoredTokens();
      if (accessToken) {
        await authService.logout();
      }
    } catch {
      // Clear local session regardless of server reachability
    } finally {
      clearStoredTokens();
      setUser(null);
    }
  };

  const updateProfile = async (payload: ProfileUpdatePayload): Promise<UserProfile> => {
    const updated = await authService.updateProfile(payload);
    setUser(updated);
    return updated;
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: Boolean(user),
        isLoading,
        login,
        register,
        logout,
        updateProfile,
        refreshProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used inside an AuthProvider.');
  }
  return ctx;
}
