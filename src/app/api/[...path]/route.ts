import { createClient } from '@/app/lib/supabase/server';
import { logServerEvent } from '@/app/lib/server-logger';

export const dynamic = 'force-dynamic';

type Ctx = { params: Promise<{ path: string[] }> };

async function proxy(req: Request, { params }: Ctx) {
  const { path } = await params;
  const startedAt = Date.now();
  const requestedResource = path[0] ?? 'unknown';
  const resource = /^[a-z][a-z0-9-]{0,31}$/.test(requestedResource)
    ? requestedResource
    : 'other';
  const { search } = new URL(req.url);
  const apiUrl = (process.env.API_URL || 'http://localhost:8080').replace(
    /\/+$/,
    '',
  );
  const target = `${apiUrl}/api/${path.join('/')}${search}`;

  try {
    const headers = new Headers(req.headers);
    headers.delete('host');
    // Weather is public; clothing reads are public but may also use a session.
    const isPublicRequest = path[0] === 'weather';
    if (!isPublicRequest) {
      headers.delete('authorization');
      const supabase = await createClient();
      const {
        data: { session },
        error,
      } = await supabase.auth.getSession();
      if (error) throw error;
      if (session?.access_token) {
        headers.set('authorization', `Bearer ${session.access_token}`);
      }
    }

    const res = await fetch(target, {
      method: req.method,
      headers,
      body: ['GET', 'HEAD'].includes(req.method) ? undefined : req.body,
      cache: 'no-store',
      // @ts-expect-error required by Node for streaming request bodies
      duplex: 'half',
    });

    const durationMs = Date.now() - startedAt;
    const level =
      res.status >= 500 ? 'error' : res.status >= 400 ? 'warn' : 'info';
    logServerEvent(level, 'api_proxy_request', {
      method: req.method,
      resource,
      status: res.status,
      durationMs,
    });

    // dropping stale encoding headers
    const out = new Headers(res.headers);
    out.delete('content-encoding');
    out.delete('content-length');

    return new Response(res.body, { status: res.status, headers: out });
  } catch (error) {
    const errorName = error instanceof Error ? error.name : 'UnknownError';
    logServerEvent('error', 'api_proxy_failed', {
      method: req.method,
      resource,
      durationMs: Date.now() - startedAt,
      errorName,
    });
    throw error;
  }
}

export {
  proxy as GET,
  proxy as POST,
  proxy as PUT,
  proxy as PATCH,
  proxy as DELETE,
};
