import { createServerClient } from '@supabase/ssr';
import { NextResponse, type NextRequest } from 'next/server';
import type { Database } from '@/app/types/supabase';
import {
  SESSION_ACTIVITY_COOKIE,
  SESSION_IDLE_TIMEOUT_SECONDS,
} from './session-activity';

export async function updateSession(request: NextRequest) {
  let supabaseResponse = NextResponse.next({
    request,
  });

  // With Fluid compute, don't put this client in a global environment
  // variable. Always create a new one on each request.
  const supabase = createServerClient<Database>(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
    {
      cookies: {
        getAll() {
          return request.cookies.getAll();
        },
        setAll(cookiesToSet, headers) {
          cookiesToSet.forEach(({ name, value }) =>
            request.cookies.set(name, value),
          );
          supabaseResponse = NextResponse.next({
            request,
          });
          cookiesToSet.forEach(({ name, value, options }) =>
            supabaseResponse.cookies.set(name, value, options),
          );
          Object.entries(headers).forEach(([key, value]) =>
            supabaseResponse.headers.set(key, value),
          );
        },
      },
    },
  );

  // Do not run code between createServerClient and
  // supabase.auth.getClaims(). A simple mistake could make it very hard to debug
  // issues with users being randomly logged out.

  // IMPORTANT: If you remove getClaims() and you use server-side rendering
  // with the Supabase client, your users may be randomly logged out.
  const { data, error } = await supabase.auth.getClaims();
  const isInvalidSession =
    error?.code === 'refresh_token_not_found' ||
    error?.code === 'refresh_token_already_used' ||
    error?.code === 'session_expired';

  if (error && !isInvalidSession) {
    throw error;
  }

  const user = isInvalidSession ? undefined : data?.claims;
  const activityCookie = request.cookies.get(SESSION_ACTIVITY_COOKIE);
  const isActivityRoute =
    request.nextUrl.pathname === '/auth/activity' &&
    request.method === 'POST';
  const isProtectedRoute =
    request.nextUrl.pathname === '/settings' ||
    request.nextUrl.pathname.startsWith('/settings/');

  if (user && !activityCookie && !isActivityRoute) {
    const { error: signOutError } = await supabase.auth.signOut({
      scope: 'local',
    });
    if (signOutError) {
      throw signOutError;
    }

    supabaseResponse.cookies.delete(SESSION_ACTIVITY_COOKIE);

    if (!isProtectedRoute) {
      return supabaseResponse;
    }
  } else if (user && !isActivityRoute) {
    supabaseResponse.cookies.set(SESSION_ACTIVITY_COOKIE, `${Date.now()}`, {
      httpOnly: true,
      maxAge: SESSION_IDLE_TIMEOUT_SECONDS,
      path: '/',
      sameSite: 'lax',
      secure: request.nextUrl.protocol === 'https:',
    });
  } else if (!user) {
    supabaseResponse.cookies.delete(SESSION_ACTIVITY_COOKIE);
  }

  if (!user && isProtectedRoute) {
    const url = request.nextUrl.clone();
    url.pathname = '/login';
    url.searchParams.set(
      'next',
      `${request.nextUrl.pathname}${request.nextUrl.search}`,
    );
    const redirectResponse = NextResponse.redirect(url);
    supabaseResponse.cookies
      .getAll()
      .forEach((cookie) => redirectResponse.cookies.set(cookie));
    redirectResponse.cookies.delete(SESSION_ACTIVITY_COOKIE);
    return redirectResponse;
  }

  if (user && !activityCookie && isProtectedRoute) {
    const url = request.nextUrl.clone();
    url.pathname = '/login';
    url.searchParams.set(
      'next',
      `${request.nextUrl.pathname}${request.nextUrl.search}`,
    );
    const redirectResponse = NextResponse.redirect(url);
    supabaseResponse.cookies
      .getAll()
      .forEach((cookie) => redirectResponse.cookies.set(cookie));
    redirectResponse.cookies.delete(SESSION_ACTIVITY_COOKIE);
    return redirectResponse;
  }

  // IMPORTANT: You *must* return the supabaseResponse object as it is. If you're
  // creating a new response object with NextResponse.next() make sure to:
  // 1. Pass the request in it, like so:
  //    const myNewResponse = NextResponse.next({ request })
  // 2. Copy over the cookies, like so:
  //    myNewResponse.cookies.setAll(supabaseResponse.cookies.getAll())
  // 3. Change the myNewResponse object to fit your needs, but avoid changing
  //    the cookies!
  // 4. Finally:
  //    return myNewResponse
  // If this is not done, you may be causing the browser and server to go out
  // of sync and terminate the user's session prematurely!

  return supabaseResponse;
}
