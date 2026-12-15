import { beforeEach, describe, expect, it, vi } from 'vitest';

vi.mock('../app/lib/server-logger', () => ({
  logServerEvent: vi.fn(),
}));

import { NextRequest } from 'next/server';
import { POST } from '../app/api/client-logs/route';

describe('client logs route', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('rejects oversized request bodies while reading the stream', async () => {
    const url = 'http://localhost/api/client-logs';
    const request = new NextRequest(url, {
      method: 'POST',
      headers: { origin: 'http://localhost' },
      body: JSON.stringify({ event: 'login_flow_failed', errorName: 'x'.repeat(1100) }),
    });

    const response = await POST(request);

    expect(response.status).toBe(413);
  });

  it('accepts a bounded, valid client log', async () => {
    const url = 'http://localhost/api/client-logs';
    const request = new NextRequest(url, {
      method: 'POST',
      headers: { origin: 'http://localhost' },
      body: JSON.stringify({
        event: 'login_flow_failed',
        errorName: 'TypeError',
      }),
    });

    const response = await POST(request);

    expect(response.status).toBe(204);
  });
});
