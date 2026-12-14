import { createServerClient } from '@supabase/ssr';
import { type NextRequest, NextResponse } from 'next/server';
import type { Database } from '@/app/types/supabase';
import { SESSION_ACTIVITY_COOKIE } from '@/app/lib/supabase/session-activity';
import { logServerEvent } from '@/app/lib/server-logger';

export async function POST(request: NextRequest) {
  if (request.headers.get('origin') !== request.nextUrl.origin) {
    return NextResponse.json(
      { error: 'Invalid request origin' },
      { status: 403 },
    );
  }

  const response = NextResponse.redirect(new URL('/', request.url), 303);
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

  const hasAuthCookie = request.cookies
    .getAll()
    .some(({ name, value }) => name.startsWith('sb-') && value);
  const { error } = hasAuthCookie
    ? await supabase.auth.signOut({ scope: 'local' })
    : { error: null };

  request.cookies
    .getAll()
    .filter(
      ({ name }) => name.startsWith('sb-') || name === SESSION_ACTIVITY_COOKIE,
    )
    .forEach(({ name }) => {
      response.cookies.set(name, '', {
        maxAge: 0,
        path: '/',
        sameSite: 'lax',
        secure: request.nextUrl.protocol === 'https:',
      });
    });

  if (error) {
    logServerEvent('error', 'auth_logout_failed', {
      errorName: error.name,
    });
    return NextResponse.json(
      { error: 'Utloggningen kunde inte slutföras helt.' },
      { status: 502, headers: response.headers },
    );
  }

  return response;
}
