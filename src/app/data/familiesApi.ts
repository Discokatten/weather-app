import type { Tables } from '@/app/types/supabase';
import type { Clothes } from '@/app/interfaces/clothesInterfaces';
import { getApiBaseUrl } from '@/app/lib/api-url';

export type FamilyMember = Pick<
  Tables<'family_members'>,
  'user_id' | 'member_role' | 'joined_at'
> & {
  name: string | null;
};

export interface FamilyOverview {
  members: FamilyMember[];
  clothes: Clothes[];
}

export class FamilyApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
  ) {
    super(message);
    this.name = 'FamilyApiError';
  }
}

const getBaseUrl = () =>
  typeof window === 'undefined'
    ? `${getApiBaseUrl()}/api/families`
    : '/api/families';

export async function getFamilyOverview(
  familyId: string,
  accessToken?: string,
): Promise<FamilyOverview> {
  const headers = new Headers({ Accept: 'application/json' });
  if (accessToken) headers.set('Authorization', `Bearer ${accessToken}`);

  const response = await fetch(
    `${getBaseUrl()}/${encodeURIComponent(familyId)}/overview`,
    {
      headers,
      cache: 'no-store',
    },
  );
  if (!response.ok) {
    let message = `Family API request failed (${response.status})`;
    try {
      const payload: unknown = await response.json();
      if (
        typeof payload === 'object' &&
        payload !== null &&
        'error' in payload &&
        typeof payload.error === 'string'
      ) {
        message = payload.error;
      }
    } catch {
      // Keep the status-based message for non-JSON API responses.
    }
    throw new FamilyApiError(response.status, message);
  }

  return response.json();
}

export async function createFamilyInvite(
  familyId: string,
  email: string,
): Promise<{ invite_code: string; expires_at: string }> {
  const response = await fetch(
    `${getBaseUrl()}/${encodeURIComponent(familyId)}/invites`,
    {
      method: 'POST',
      headers: {
        Accept: 'application/json',
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email }),
      cache: 'no-store',
    },
  );

  if (!response.ok) {
    let message = `Family invite failed (${response.status})`;
    try {
      const payload: unknown = await response.json();
      if (
        typeof payload === 'object' &&
        payload !== null &&
        'error' in payload &&
        typeof payload.error === 'string'
      ) {
        message = payload.error;
      }
    } catch {
      // Keep the status-based message for non-JSON API responses.
    }
    throw new FamilyApiError(response.status, message);
  }

  return response.json();
}
