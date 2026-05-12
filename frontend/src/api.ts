const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export type ApiError = {
  detail?: string;
};

export function getToken() {
  return localStorage.getItem('crm_token');
}

export function setToken(token: string) {
  localStorage.setItem('crm_token', token);
}

export function clearToken() {
  localStorage.removeItem('crm_token');
}

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string>),
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let message = `Request failed with ${response.status}`;
    try {
      const data = (await response.json()) as ApiError;
      message = data.detail || message;
    } catch {
      // Ignore JSON parse errors.
    }
    throw new Error(message);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

export { API_URL };
