import { createServerClient } from '@supabase/ssr';
import { type NextRequest, NextResponse } from 'next/server';
import type { Database } from '@/app/types/supabase';
import {
  SESSION_ACTIVITY_COOKIE,
  SESSION_IDLE_TIMEOUT_SECONDS,
} from '@/app/lib/supabase/session-activity';
import { logServerEvent } from '@/app/lib/server-logger';

export async function GET(request: NextRequest) {
  const requestUrl = new URL(request.url);
  const code = requestUrl.searchParams.get('code');
  const inviteToken = requestUrl.searchParams.get('invite_token');

  if (!code) {
    const errorUrl = new URL('/register', requestUrl);
    errorUrl.searchParams.set('error', 'confirmation');
    if (inviteToken) errorUrl.searchParams.set('invite_token', inviteToken);
    return NextResponse.redirect(errorUrl);
  }

  const successUrl = inviteToken
    ? new URL(`/invite?token=${encodeURIComponent(inviteToken)}`, requestUrl)
    : new URL('/settings', requestUrl);
  const response = NextResponse.redirect(successUrl);
  const supabase = createServerClient<Database>(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
    {
      cookies: {
        getAll() {
          return request.cookies.getAll();
        },
        setAll(cookiesToSet) {
          cookiesToSet.forEach(({ name, value, options }) => {
            request.cookies.set(name, value);
            response.cookies.set(name, value, options);
          });
        },
      },
    },
  );

  const { error } = await supabase.auth.exchangeCodeForSession(code);
  if (error) {
    logServerEvent('error', 'auth_callback_exchange_failed', {
      errorCode: error.code,
      errorName: error.name,
      status: error.status,
    });
    const errorUrl = new URL('/register', requestUrl);
    errorUrl.searchParams.set('error', 'confirmation');
    if (inviteToken) errorUrl.searchParams.set('invite_token', inviteToken);
    const errorResponse = NextResponse.redirect(errorUrl);
    response.cookies
      .getAll()
      .forEach((cookie) => errorResponse.cookies.set(cookie));
    return errorResponse;
  }

  response.cookies.set(SESSION_ACTIVITY_COOKIE, `${Date.now()}`, {
    maxAge: SESSION_IDLE_TIMEOUT_SECONDS,
    path: '/',
    sameSite: 'lax',
    secure: requestUrl.protocol === 'https:',
  });
  return response;
}
