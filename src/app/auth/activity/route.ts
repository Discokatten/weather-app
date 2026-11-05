import { NextResponse, type NextRequest } from 'next/server';
import { cookies } from 'next/headers';
import { createClient } from '@/app/lib/supabase/server';
import {
  SESSION_ACTIVITY_COOKIE,
  SESSION_IDLE_TIMEOUT_SECONDS,
} from '@/app/lib/supabase/session-activity';

export async function POST(request: NextRequest) {
  // Only accept activity updates initiated by this app to prevent cross-site requests.
  if (request.headers.get('origin') !== request.nextUrl.origin) {
    return NextResponse.json(
      { error: 'Invalid request origin' },
      { status: 403 },
    );
  }

  const supabase = await createClient();
  const { data, error } = await supabase.auth.getClaims();
  if (error) {
    throw error;
  }
  if (!data?.claims) {
    return NextResponse.json(
      { error: 'Authentication required' },
      { status: 401 },
    );
  }

  // Only the server can refresh this HttpOnly cookie after verifying the session.
  const cookieStore = await cookies();
  cookieStore.set(SESSION_ACTIVITY_COOKIE, `${Date.now()}`, {
    httpOnly: true,
    maxAge: SESSION_IDLE_TIMEOUT_SECONDS,
    path: '/',
    sameSite: 'lax',
    secure: request.nextUrl.protocol === 'https:',
  });

  return new NextResponse(null, { status: 204 });
}
