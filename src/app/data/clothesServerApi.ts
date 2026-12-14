import 'server-only';

import {
  getAllClothes,
  getClothesById,
  getClothingRecommendations,
  type GetAllClothesOptions,
} from '@/app/data/clothesApi';
import { getAccessToken } from '@/app/lib/supabase/server';

export async function getAllClothesForCurrentUser(
  options: Omit<GetAllClothesOptions, 'accessToken'> = {},
) {
  return getAllClothes({
    ...options,
    accessToken: await getAccessToken(),
  });
}

export async function getClothesByIdForCurrentUser(id: number) {
  return getClothesById(id, await getAccessToken());
}

export async function getClothingRecommendationsForCurrentUser(
  temperature: number | null,
  precipitationProbability: number | null,
  rain: number | null,
) {
  return getClothingRecommendations(
    temperature,
    precipitationProbability,
    rain,
    await getAccessToken(),
  );
}
