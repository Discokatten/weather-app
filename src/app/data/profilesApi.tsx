import type { Profile, ProfileInput } from '../interfaces/profileInterfaces';
import { ApiError } from './clothesApi';
import { getApiBaseUrl } from '@/app/lib/api-url';

export { ApiError };

const getBaseUrl = () =>
  typeof window === 'undefined'
    ? `${getApiBaseUrl()}/api/profile`
    : '/api/profile';

interface ProfileRequestOptions extends RequestInit {
  accessToken?: string;
}

async function request(
  path: string,
  { accessToken, headers, ...options }: ProfileRequestOptions = {},
): Promise<Response> {
  const requestHeaders = new Headers(headers);
  requestHeaders.set('Accept', 'application/json');
  if (accessToken) {
    requestHeaders.set('Authorization', `Bearer ${accessToken}`);
  }

  const response = await fetch(`${getBaseUrl()}${path}`, {
    ...options,
    headers: requestHeaders,
    cache: 'no-store',
  });
  if (response.ok) return response;

  let payload: unknown;
  try {
    payload = await response.json();
  } catch {
    payload = null;
  }

  const errors =
    typeof payload === 'object' &&
    payload !== null &&
    'errors' in payload &&
    Array.isArray(payload.errors)
      ? payload.errors.filter(
          (error): error is string => typeof error === 'string',
        )
      : typeof payload === 'object' &&
          payload !== null &&
          'error' in payload &&
          typeof payload.error === 'string'
        ? [payload.error]
        : [`Profile API request failed (${response.status})`];
  throw new ApiError(errors, response.status);
}

async function requestJson<T>(
  path: string,
  options?: ProfileRequestOptions,
): Promise<T> {
  const response = await request(path, options);
  return response.json();
}

export async function getCurrentProfile(
  accessToken?: string,
): Promise<Profile | null> {
  const data = await requestJson<{ user: Profile | null }>('', {
    accessToken,
  });
  return data.user;
}

export async function getProfileById(
  id: number,
  accessToken?: string,
): Promise<Profile> {
  const data = await requestJson<{ user: Profile }>(`/${id}`, {
    accessToken,
  });
  return data.user;
}

export async function createProfile(profile: ProfileInput): Promise<Profile> {
  const data = await requestJson<{ user: Profile }>('', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(profile),
  });
  return data.user;
}

export async function updateProfile(
  id: number,
  profile: ProfileInput,
): Promise<Profile> {
  const data = await requestJson<{ user: Profile }>(`/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(profile),
  });
  return data.user;
}

export async function deleteProfile(id: number): Promise<void> {
  await request(`/${id}`, { method: 'DELETE' });
}
