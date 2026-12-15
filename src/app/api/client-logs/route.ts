import { NextRequest, NextResponse } from 'next/server';
import { logServerEvent } from '@/app/lib/server-logger';
import { createFixedWindowLimiter } from '@/app/lib/client-log-rate-limit';

const allowClientLog = createFixedWindowLimiter(60, 60_000);
const MAX_CLIENT_LOG_BYTES = 1024;

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null;
}

function isSafeLabel(value: unknown): value is string {
  return (
    typeof value === 'string' &&
    /^[A-Za-z0-9_.-]{1,80}$/.test(value)
  );
}

function isOptionalSafeLabel(value: unknown): value is string | undefined {
  return value === undefined || isSafeLabel(value);
}

function isOptionalStatus(value: unknown): value is number | undefined {
  return (
    value === undefined ||
    (typeof value === 'number' &&
      Number.isInteger(value) &&
      value >= 100 &&
      value <= 599)
  );
}

async function readClientLogBody(
  request: NextRequest,
): Promise<string | null> {
  const reader = request.body?.getReader();
  if (!reader) return '';

  const chunks: Uint8Array[] = [];
  let totalBytes = 0;
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    totalBytes += value.byteLength;
    if (totalBytes > MAX_CLIENT_LOG_BYTES) {
      await reader.cancel();
      return null;
    }
    chunks.push(value);
  }

  const bytes = new Uint8Array(totalBytes);
  let offset = 0;
  for (const chunk of chunks) {
    bytes.set(chunk, offset);
    offset += chunk.byteLength;
  }
  return new TextDecoder().decode(bytes);
}

export async function POST(request: NextRequest) {
  if (request.headers.get('origin') !== request.nextUrl.origin) {
    return new NextResponse(null, { status: 403 });
  }

  if (!allowClientLog()) {
    return new NextResponse(null, {
      status: 429,
      headers: { 'Retry-After': '60' },
    });
  }

  const body = await readClientLogBody(request);
  if (body === null) {
    return new NextResponse(null, { status: 413 });
  }

  let payload: unknown;
  try {
    payload = JSON.parse(body);
  } catch {
    return new NextResponse(null, { status: 400 });
  }

  if (!isRecord(payload)) {
    return new NextResponse(null, { status: 400 });
  }

  switch (payload.event) {
    case 'login_failed':
      if (
        !isOptionalStatus(payload.status) ||
        !isOptionalSafeLabel(payload.code)
      ) {
        return new NextResponse(null, { status: 400 });
      }
      logServerEvent('warn', 'client_error', {
        clientEvent: payload.event,
        status: payload.status,
        code: payload.code,
      });
      break;
    case 'login_flow_failed':
    case 'clothes_delete_failed':
      if (!isSafeLabel(payload.errorName)) {
        return new NextResponse(null, { status: 400 });
      }
      logServerEvent('error', 'client_error', {
        clientEvent: payload.event,
        errorName: payload.errorName,
      });
      break;
    default:
      return new NextResponse(null, { status: 400 });
  }

  return new NextResponse(null, { status: 204 });
}
