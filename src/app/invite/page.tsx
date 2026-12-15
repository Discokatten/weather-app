import type { Metadata } from 'next';
import Link from 'next/link';
import { redirect } from 'next/navigation';
import {
  acceptFamilyInviteFromLink,
  FamilyApiError,
} from '@/app/data/familiesApi';
import { getAccessToken } from '@/app/lib/supabase/server';

export const dynamic = 'force-dynamic';
export const metadata: Metadata = { referrer: 'no-referrer' };

function InviteMessage({
  token,
  error,
}: {
  token?: string;
  error?: string;
}) {
  if (!token) {
    return (
      <p className='mt-4 text-red-300' role='alert'>
        Inbjudningslänken saknar en giltig kod.
      </p>
    );
  }

  const invitePath = `/invite?token=${encodeURIComponent(token)}`;
  const loginUrl = `/login?next=${encodeURIComponent(invitePath)}`;
  const registerUrl = `/register?invite_token=${encodeURIComponent(token)}`;

  return (
    <>
      <p className='mt-4 text-theme-100'>
        Logga in eller skapa ett konto med e-postadressen som inbjudan skickades
        till. När kontot är verifierat kopplas du till familjen direkt.
      </p>
      {error && (
        <p className='mt-4 text-red-300' role='alert'>
          {error}
        </p>
      )}
      <div className='mt-6 flex flex-col gap-3'>
        <Link
          className='rounded-full bg-theme-blue-700 px-6 py-3 text-center font-medium text-white hover:bg-theme-blue-500'
          href={loginUrl}
        >
          Logga in
        </Link>
        <Link
          className='rounded-full border border-theme-600 px-6 py-3 text-center font-medium text-white hover:bg-theme-800'
          href={registerUrl}
        >
          Skapa konto
        </Link>
      </div>
    </>
  );
}

export default async function InvitePage({
  searchParams,
}: {
  searchParams: Promise<{ token?: string | string[] }>;
}) {
  const params = await searchParams;
  const token = typeof params.token === 'string' ? params.token : undefined;
  let errorMessage: string | undefined;

  if (token) {
    const accessToken = await getAccessToken();
    if (accessToken) {
      try {
        await acceptFamilyInviteFromLink(token, accessToken);
      } catch (error) {
        if (!(error instanceof FamilyApiError)) throw error;
        errorMessage = error.message;
      }

      if (!errorMessage) redirect('/settings');
    }
  }

  return (
    <main className='mx-auto w-full max-w-xl px-4 py-10'>
      <section className='rounded-3xl border border-theme-700 bg-theme-900 p-6 shadow-xl'>
        <h1 className='text-2xl font-semibold text-white'>Familjeinbjudan</h1>
        <InviteMessage token={token} error={errorMessage} />
      </section>
    </main>
  );
}
