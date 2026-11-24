import type {
  Clothes,
  ClothesSize,
  ValidSeasons,
  ValidWeather,
} from '../interfaces/clothesInterfaces';
import { getAccessToken } from '../lib/supabase/server';
export class ApiError extends Error {
  errors: string[];
  constructor(
    errors: string[],
    readonly status?: number,
  ) {
    super(errors.join('\n') || 'Clothes API request failed');
    this.errors = errors;
    this.name = 'ApiError';
  }
}
const BASEURL =
  typeof window === 'undefined'
    ? `${(process.env.API_URL || 'http://localhost:8080').replace(/\/+$/, '')}/api/clothes`
    : '/api/clothes';

export interface GetAllClothesOptions {
  size?: ClothesSize;
  season?: ValidSeasons;
  weather?: ValidWeather;
  accessToken?: string;
}

interface ClothesRequestOptions extends RequestInit {
  accessToken?: string;
}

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
        : [`Clothes API request failed (${response.status})`];

  throw new ApiError(errors, response.status);
}

async function request(
  path: string,
  { accessToken, headers, ...options }: ClothesRequestOptions = {},
): Promise<Response> {
  const requestHeaders = new Headers(headers);
  if (accessToken) {
    requestHeaders.set('Authorization', `Bearer ${accessToken}`);
  }

  const response = await fetch(`${BASEURL}${path}`, {
    ...options,
    headers: requestHeaders,
  });
  await checkResponse(response);
  return response;
}

async function requestJson<T>(
  path: string,
  options?: ClothesRequestOptions,
): Promise<T> {
  const response = await request(path, options);
  return response.json();
}

export const getAllClothes = async ({
  size,
  season,
  weather,
  accessToken,
}: GetAllClothesOptions = {}) => {
  const params = new URLSearchParams();

  if (size !== undefined) params.set('size', String(size));
  if (season !== undefined) params.set('season', season);
  if (weather !== undefined) params.set('weather', weather);

  const query = params.toString();
  const data = await requestJson<{ clothes: Clothes[] }>(
    `${query ? `?${query}` : ''}`,
    { accessToken, cache: 'no-store' },
  );
  return data.clothes;
};

export const getClothingRecommendations = async (
  temperature: number | null,
  precipitationProbability: number | null,
  rain: number | null,
  accessToken?: string,
): Promise<Clothes[]> => {
  const params = new URLSearchParams();
  if (temperature !== null) params.set('temperature', String(temperature));
  if (precipitationProbability !== null) {
    params.set('precipitation_probability', String(precipitationProbability));
  }
  if (rain !== null) params.set('rain', String(rain));

  const query = params.toString();
  const data = await requestJson<{ clothes: Clothes[] }>(
    `/recommendations${query ? `?${query}` : ''}`,
    { accessToken, cache: 'no-store' },
  );
  return data.clothes;
};

export const getClothesById = async (
  id: number,
  accessToken?: string,
): Promise<Clothes> => {
  const data = await requestJson<{ clothes: Clothes }>(`/${id}`, {
    accessToken,
  });
  return data.clothes;
};

export const createClothes = async (data: Clothes): Promise<void> => {
  await request('', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
};

export const updateClothes = async (
  id: number,
  data: Clothes,
): Promise<void> => {
  await request(`/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
};

export const deleteClothes = async (id: number): Promise<void> => {
  await request(`/${id}`, {
    method: 'DELETE',
  });
};
