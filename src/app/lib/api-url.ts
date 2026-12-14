interface ApiUrlEnvironment {
  API_URL?: string;
  NODE_ENV?: string;
  VERCEL?: string;
}

export function getApiBaseUrl(env: ApiUrlEnvironment = process.env): string {
  const configuredUrl = env.API_URL?.trim();
  if (!configuredUrl) {
    if (env.NODE_ENV === 'development') {
      return 'http://localhost:8080';
    }

    throw new Error('API_URL must be configured outside local development.');
  }

  const normalizedUrl = configuredUrl.replace(/\/+$/, '');
  let url: URL;
  try {
    url = new URL(normalizedUrl);
  } catch {
    throw new Error('API_URL must be an absolute HTTP or HTTPS URL.');
  }

  if (url.protocol !== 'http:' && url.protocol !== 'https:') {
    throw new Error('API_URL must use HTTP or HTTPS.');
  }

  if (
    env.VERCEL === '1' &&
    env.NODE_ENV !== 'development' &&
    url.protocol !== 'https:'
  ) {
    throw new Error('API_URL must use HTTPS.');
  }

  return normalizedUrl;
}
