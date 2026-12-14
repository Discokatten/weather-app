'use client';

export type ClientErrorEvent =
  | { event: 'login_failed'; status?: number; code?: string }
  | { event: 'login_flow_failed'; errorName: string }
  | { event: 'clothes_delete_failed'; errorName: string };

export function reportClientError(errorEvent: ClientErrorEvent) {
  void fetch('/api/client-logs', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
    keepalive: true,
    body: JSON.stringify(errorEvent),
  }).catch((error: unknown) => {
    const errorName = error instanceof Error ? error.name : 'UnknownError';
    console.warn(`[client] Failed to send error log (${errorName})`);
  });
}
