import type {
  Clothes,
  ClothesSize,
  ValidSeasons,
  ValidWeather,
} from '../interfaces/clothesInterfaces';
export class ApiError extends Error {
  errors: string[];
  constructor(errors: string[], readonly status?: number) {
    super(errors.join('\n') || 'Clothes API request failed');
    this.errors = errors;
    this.name = 'ApiError';
  }
}
const BASEURL =
  typeof window === 'undefined'
    ? `${(process.env.API_URL || 'http://localhost:8080').replace(/\/+$/, '')}/api/clothes`
    : '/api/clothes';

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
      ? payload.errors.filter((error): error is string => typeof error === 'string')
      : typeof payload === 'object' &&
          payload !== null &&
          'error' in payload &&
          typeof payload.error === 'string'
        ? [payload.error]
        : [`Clothes API request failed (${response.status})`];

  throw new ApiError(errors, response.status);
}

export const getAllClothes = async (
  size?: ClothesSize,
  season?: ValidSeasons,
  weather?: ValidWeather,
) => {
  const params = new URLSearchParams();

  if (size !== undefined) params.set('size', String(size));
  if (season !== undefined) params.set('season', season);
  if (weather !== undefined) params.set('weather', weather);

  const query = params.toString();
  const res = await fetch(`${BASEURL}${query ? `?${query}` : ''}`, {
    cache: 'no-store',
  });
  await checkResponse(res);

  const data: { clothes: Clothes[] } = await res.json();

  return data.clothes;
};
export const getClothesById = async (id: number): Promise<Clothes> => {
  const res = await fetch(`${BASEURL}/${id}`);

  await checkResponse(res);

  const data: { clothes: Clothes } = await res.json();
  return data.clothes;
};
export const createClothes = async (data: Clothes): Promise<void> => {
  const res = await fetch(BASEURL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });

  await checkResponse(res);
};

export const updateClothes = async (
  id: number,
  data: Clothes,
): Promise<void> => {
  const res = await fetch(`${BASEURL}/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });

  await checkResponse(res);
};
export const deleteClothes = async (id: number): Promise<void> => {
  const res = await fetch(`${BASEURL}/${id}`, {
    method: 'DELETE',
    headers: { 'Content-Type': 'application/json' },
  });

  await checkResponse(res);
};
