import 'server-only';

import {
  getFamilyJoinRequests,
  getFamilyOverview,
} from '@/app/data/familiesApi';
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

export async function getFamilyJoinRequestsForCurrentUser(familyId: string) {
  const accessToken = await getAccessToken();
  return getFamilyJoinRequests(familyId, accessToken);
}
