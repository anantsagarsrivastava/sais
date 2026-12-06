import { apiRequest } from '@/services/api';
import type {
  LoginPayload,
  MessageResponse,
  ProfileUpdatePayload,
  RegisterPayload,
  ResetPasswordPayload,
  TokenResponse,
  UserProfile,
} from '@/types/auth';

export const authService = {
  register(payload: RegisterPayload): Promise<TokenResponse> {
    return apiRequest<TokenResponse>('/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  login(payload: LoginPayload): Promise<TokenResponse> {
    return apiRequest<TokenResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  logout(): Promise<MessageResponse> {
    return apiRequest<MessageResponse>('/auth/logout', {
      method: 'POST',
      auth: true,
      retryOn401: false,
    });
  },

  forgotPassword(email: string): Promise<MessageResponse> {
    return apiRequest<MessageResponse>('/auth/forgot-password', {
      method: 'POST',
      body: JSON.stringify({ email }),
    });
  },

  resetPassword(payload: ResetPasswordPayload): Promise<MessageResponse> {
    return apiRequest<MessageResponse>('/auth/reset-password', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  getProfile(): Promise<UserProfile> {
    return apiRequest<UserProfile>('/users/me', {
      method: 'GET',
      auth: true,
    });
  },

  updateProfile(payload: ProfileUpdatePayload): Promise<UserProfile> {
    return apiRequest<UserProfile>('/users/me', {
      method: 'PUT',
      auth: true,
      body: JSON.stringify(payload),
    });
  },
};
