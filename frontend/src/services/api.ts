const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

const ACCESS_TOKEN_KEY = 'sais_access_token';
const REFRESH_TOKEN_KEY = 'sais_refresh_token';
const STORAGE_MODE_KEY = 'sais_storage_mode';

export class ApiRequestError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = 'ApiRequestError';
    this.status = status;
  }
}

export function getStoredTokens(): {
  accessToken: string | null;
  refreshToken: string | null;
  rememberMe: boolean;
} {
  const mode = localStorage.getItem(STORAGE_MODE_KEY);
  const store = mode === 'local' ? localStorage : sessionStorage;
  return {
    accessToken: store.getItem(ACCESS_TOKEN_KEY),
    refreshToken: store.getItem(REFRESH_TOKEN_KEY),
    rememberMe: mode === 'local',
  };
}

export function saveStoredTokens(
  accessToken: string,
  refreshToken: string,
  rememberMe: boolean
): void {
  clearStoredTokens();
  const store = rememberMe ? localStorage : sessionStorage;
  localStorage.setItem(STORAGE_MODE_KEY, rememberMe ? 'local' : 'session');
  store.setItem(ACCESS_TOKEN_KEY, accessToken);
  store.setItem(REFRESH_TOKEN_KEY, refreshToken);
}

export function clearStoredTokens(): void {
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
  localStorage.removeItem(STORAGE_MODE_KEY);
  sessionStorage.removeItem(ACCESS_TOKEN_KEY);
  sessionStorage.removeItem(REFRESH_TOKEN_KEY);
}

async function extractErrorMessage(response: Response): Promise<string> {
  try {
    const data = await response.json();
    if (typeof data?.detail === 'string') {
      return data.detail;
    }
    if (Array.isArray(data?.detail) && data.detail.length > 0) {
      return data.detail
        .map((err: { msg?: string }) => err.msg || 'Validation error')
        .join('. ');
    }
  } catch {
    // Non-JSON error body
  }
  return `Request failed with status ${response.status}.`;
}

let refreshInFlight: Promise<string | null> | null = null;

async function attemptTokenRefresh(): Promise<string | null> {
  const { refreshToken, rememberMe } = getStoredTokens();
  if (!refreshToken) return null;

  if (!refreshInFlight) {
    refreshInFlight = (async () => {
      try {
        const res = await fetch(`${API_BASE_URL}/auth/refresh`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ refresh_token: refreshToken }),
        });
        if (!res.ok) {
          clearStoredTokens();
          return null;
        }
        const data = await res.json();
        saveStoredTokens(data.access_token, data.refresh_token, rememberMe);
        return data.access_token as string;
      } catch {
        return null;
      } finally {
        refreshInFlight = null;
      }
    })();
  }
  return refreshInFlight;
}

interface RequestOptions extends RequestInit {
  auth?: boolean;
  retryOn401?: boolean;
}

export async function apiRequest<T>(
  path: string,
  options: RequestOptions = {}
): Promise<T> {
  const { auth = false, retryOn401 = true, headers, ...rest } = options;
  const { accessToken } = getStoredTokens();

  const isFormData = rest.body instanceof FormData;
  const mergedHeaders: Record<string, string> = {
    ...(isFormData ? {} : { 'Content-Type': 'application/json' }),
    ...(headers as Record<string, string> | undefined),
  };

  if (auth && accessToken) {
    mergedHeaders.Authorization = `Bearer ${accessToken}`;
  }

  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...rest,
      headers: mergedHeaders,
    });
  } catch {
    throw new ApiRequestError(
      'Unable to reach the SAIS backend server. Make sure FastAPI is running on port 8000.',
      0
    );
  }

  if (response.status === 401 && auth && retryOn401) {
    const newAccessToken = await attemptTokenRefresh();
    if (newAccessToken) {
      return apiRequest<T>(path, {
        ...options,
        retryOn401: false,
      });
    }
  }

  if (!response.ok) {
    const message = await extractErrorMessage(response);
    throw new ApiRequestError(message, response.status);
  }

  return (await response.json()) as T;
}
