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

export interface FamilyJoinRequest {
  request_id: string;
  user_id: string;
  requester_name: string | null;
  requester_email: string;
  requested_at: string;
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

export async function requestFamilyJoin(
  code: string,
): Promise<{ request_id: string; status: 'pending' }> {
  const response = await fetch(
    `${getBaseUrl().replace(/\/families$/, '/family-invites')}/request`,
    {
      method: 'POST',
      headers: {
        Accept: 'application/json',
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ code }),
      cache: 'no-store',
    },
  );

  if (!response.ok) {
    let message = `Family join request failed (${response.status})`;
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

export async function acceptFamilyInviteFromLink(
  code: string,
  accessToken?: string,
): Promise<{ family_id: string }> {
  const headers = new Headers({
    Accept: 'application/json',
    'Content-Type': 'application/json',
  });
  if (accessToken) headers.set('Authorization', `Bearer ${accessToken}`);

  const response = await fetch(
    typeof window === 'undefined'
      ? `${getApiBaseUrl()}/api/family-invites/accept-link`
      : '/api/family-invites/accept-link',
    {
      method: 'POST',
      headers,
      body: JSON.stringify({ code }),
      cache: 'no-store',
    },
  );

  if (!response.ok) {
    let message = `Family invite acceptance failed (${response.status})`;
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

export async function getFamilyJoinRequests(
  familyId: string,
  accessToken?: string,
): Promise<FamilyJoinRequest[]> {
  const headers = new Headers({ Accept: 'application/json' });
  if (accessToken) headers.set('Authorization', `Bearer ${accessToken}`);
  const response = await fetch(
    `${getBaseUrl()}/${encodeURIComponent(familyId)}/join-requests`,
    { headers, cache: 'no-store' },
  );

  if (!response.ok) {
    let message = `Family join requests failed (${response.status})`;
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

  const data: { requests: FamilyJoinRequest[] } = await response.json();
  return data.requests;
}

export async function decideFamilyJoinRequest(
  familyId: string,
  requestId: string,
  decision: 'approve' | 'reject',
): Promise<void> {
  const response = await fetch(
    `${getBaseUrl()}/${encodeURIComponent(familyId)}/join-requests/${encodeURIComponent(requestId)}/${decision}`,
    {
      method: 'POST',
      headers: { Accept: 'application/json' },
      cache: 'no-store',
    },
  );

  if (!response.ok) {
    let message = `Could not ${decision} family join request (${response.status})`;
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
}
