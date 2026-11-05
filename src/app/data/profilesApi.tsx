import { Profile } from '../interfaces/profileInterfaces';

export class ApiError extends Error {
  errors: string[];
  constructor(errors: string[], readonly status?: number) {
    super(errors.join('\n') || 'Profile API request failed');
    this.errors = errors;
    this.name = 'ApiError';
  }
}

const BASEURL =
  typeof window === 'undefined'
    ? `${(process.env.API_URL || 'http://localhost:8080').replace(/\/+$/, '')}/api/profile`
    : '/api/profile';

async function checkResponse(response: Response): Promise<void> {
  if (response.ok) return;

  let payload: unknown;
  try {
    payload = await response.json();
  } catch {
    payload = null;
  }

  const errors =
    typeof payload === 'object' &&
    payload !== null &&
    'error' in payload &&
    typeof payload.error === 'string'
      ? [payload.error]
      : [`Profile API request failed (${response.status})`];
  throw new ApiError(errors, response.status);
}

export const getAllProfiles = async (accessToken?: string) => {
  const res = await fetch(`${BASEURL}`, {
    headers: accessToken ? { Authorization: `Bearer ${accessToken}` } : {},
    cache: 'no-store',
  });
  await checkResponse(res);
  const data = await res.json();
  return data.users;
};
export const getProfileById = async (
  id: number,
  accessToken?: string,
): Promise<Profile> => {
  const res = await fetch(`${BASEURL}/${id}`, {
    headers: accessToken ? { Authorization: `Bearer ${accessToken}` } : {},
    cache: 'no-store',
  });
  await checkResponse(res);
  const data = await res.json();
  return data.user;
};
export const createProfile = async (profile: Profile): Promise<void> => {
  const res = await fetch(BASEURL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(profile),
  });

  await checkResponse(res);
  return res.json();
};

export const updateProfile = async (
  id: number,
  profile: Profile,
): Promise<void> => {
  const res = await fetch(`${BASEURL}/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(profile),
  });

  await checkResponse(res);
  return res.json();
};
export const deleteProfile = async (id: number): Promise<void> => {
  const res = await fetch(`${BASEURL}/${id}`, {
    method: 'DELETE',
    headers: { 'Content-Type': 'application/json' },
  });

  await checkResponse(res);

  return res.json();
};
