import { describe, expect, it } from 'vitest';
import { getApiBaseUrl } from '../app/lib/api-url';

describe('getApiBaseUrl', () => {
  it('uses localhost only in development when no URL is configured', () => {
    expect(getApiBaseUrl({ NODE_ENV: 'development' })).toBe(
      'http://localhost:8080',
    );
  });

  it('normalizes a configured production API URL', () => {
    expect(
      getApiBaseUrl({
        API_URL: 'https://api.example.com///',
        NODE_ENV: 'production',
      }),
    ).toBe('https://api.example.com');
  });

  it('rejects a missing production URL', () => {
    expect(() => getApiBaseUrl({ NODE_ENV: 'production' })).toThrow(
      'API_URL must be configured outside local development.',
    );
  });

  it('requires HTTPS when deployed to Vercel', () => {
    expect(() =>
      getApiBaseUrl({
        API_URL: 'http://api.example.com',
        NODE_ENV: 'production',
        VERCEL: '1',
      }),
    ).toThrow('API_URL must use HTTPS on Vercel.');
  });

  it('allows localhost for local Vercel development', () => {
    expect(
      getApiBaseUrl({
        API_URL: 'http://localhost:8080',
        NODE_ENV: 'development',
        VERCEL: '1',
      }),
    ).toBe('http://localhost:8080');
  });
});
