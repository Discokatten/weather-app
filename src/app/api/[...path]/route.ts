export const dynamic = 'force-dynamic';

type Ctx = { params: Promise<{ path: string[] }> };

async function proxy(req: Request, { params }: Ctx) {
  const { path } = await params;
  const { search } = new URL(req.url);
  const apiUrl = (process.env.API_URL || 'http://localhost:8080').replace(
    /\/+$/,
    '',
  );
  const target = `${apiUrl}/api/${path.join('/')}${search}`;

  const headers = new Headers(req.headers);
  headers.delete('host');

  const res = await fetch(target, {
    method: req.method,
    headers,
    body: ['GET', 'HEAD'].includes(req.method) ? undefined : req.body,
    cache: 'no-store',
    // @ts-expect-error required by Node for streaming request bodies
    duplex: 'half',
  });

  // dropping stale encoding headers
  const out = new Headers(res.headers);
  out.delete('content-encoding');
  out.delete('content-length');

  return new Response(res.body, { status: res.status, headers: out });
}

export {
  proxy as GET,
  proxy as POST,
  proxy as PUT,
  proxy as PATCH,
  proxy as DELETE,
};
