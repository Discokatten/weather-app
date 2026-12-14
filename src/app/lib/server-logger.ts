import 'server-only';

type LogLevel = 'info' | 'warn' | 'error';
type LogDetails = Record<string, number | string | undefined>;

export function logServerEvent(
  level: LogLevel,
  event: string,
  details: LogDetails = {},
) {
  const timestamp = new Date().toISOString();
  const entry = JSON.stringify({
    ...details,
    timestamp,
    level,
    service: 'next',
    event,
  });

  console[level](entry);
}
