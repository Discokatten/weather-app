import 'server-only';

import { getFamilyOverview } from '@/app/data/familiesApi';
import { getCurrentProfile } from '@/app/data/profilesApi';
import { getAccessToken } from '@/app/lib/supabase/server';

export async function getCurrentProfileForCurrentUser() {
  const accessToken = await getAccessToken();
  return getCurrentProfile(accessToken);
}

export async function getFamilyOverviewForCurrentUser(familyId: string) {
  const accessToken = await getAccessToken();
  return getFamilyOverview(familyId, accessToken);
}
