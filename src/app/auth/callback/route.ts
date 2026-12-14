import { createServerClient } from '@supabase/ssr';
import { type NextRequest, NextResponse } from 'next/server';
import { cookies } from 'next/headers';
import type { Database } from '@/app/types/supabase';
import {
  SESSION_ACTIVITY_COOKIE,
  SESSION_IDLE_TIMEOUT_SECONDS,
} from '@/app/lib/supabase/session-activity';

export async function GET(request: NextRequest) {
  const requestUrl = new URL(request.url);
  const code = requestUrl.searchParams.get('code');

  if (!code) {
    return NextResponse.redirect(
      new URL('/register?error=confirmation', requestUrl),
    );
  }

  const cookieStore = await cookies();
  const supabase = createServerClient<Database>(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
    {
      cookies: {
        getAll() {
          return cookieStore.getAll();
        },
        setAll(cookiesToSet) {
          cookiesToSet.forEach(({ name, value, options }) => {
            cookieStore.set(name, value, options);
          });
        },
      },
    },
  );

  const { error } = await supabase.auth.exchangeCodeForSession(code);
  if (error) {
    return NextResponse.redirect(
      new URL('/register?error=confirmation', requestUrl),
    );
  }

  const response = NextResponse.redirect(new URL('/settings', requestUrl));
  response.cookies.set(SESSION_ACTIVITY_COOKIE, `${Date.now()}`, {
    maxAge: SESSION_IDLE_TIMEOUT_SECONDS,
    path: '/',
    sameSite: 'lax',
    secure: requestUrl.protocol === 'https:',
  });
  return response;
}
