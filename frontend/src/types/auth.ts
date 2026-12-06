export interface UserProfile {
  id: string;
  full_name: string;
  email: string;
  phone_number: string;
  location: string;
  is_active: boolean;
  primary_state: string | null;
  primary_district: string | null;
  preferred_units: 'metric' | 'imperial';
  experience_years: number | null;
  bio: string | null;
  created_at: string;
  updated_at: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in_minutes: number;
  user: UserProfile;
}

export interface RegisterPayload {
  full_name: string;
  email: string;
  password: string;
  confirm_password: string;
  phone_number: string;
  location: string;
}

export interface LoginPayload {
  email: string;
  password: string;
  remember_me: boolean;
}

export interface ResetPasswordPayload {
  token: string;
  new_password: string;
  confirm_password: string;
}

export interface MessageResponse {
  message: string;
  dev_reset_token?: string | null;
  email_delivery_mode?: string | null;
}

export interface ProfileUpdatePayload {
  full_name?: string;
  phone_number?: string;
  location?: string;
  primary_state?: string | null;
  primary_district?: string | null;
  preferred_units?: 'metric' | 'imperial';
  experience_years?: number | null;
  bio?: string | null;
}
