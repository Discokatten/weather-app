import {
  currentWeatherSchema,
  dailyWeatherSchema,
  hourlyWeatherSchema,
  type CurrentWeatherResponse,
  type DailyWeatherResponse,
  type HourlyWeatherResponse,
} from '@/app/interfaces/weatherInterfaces';
import { z } from 'zod';

const API_URL = (process.env.API_URL || 'http://localhost:8080').replace(
  /\/+$/,
  '',
);
const WEATHER_API_URL = `${API_URL}/api/weather`;

export class WeatherApiError extends Error {
  constructor(
    message: string,
    readonly status?: number,
  ) {
    super(message);
    this.name = 'WeatherApiError';
  }
}

async function fetchWeather<T>(
  endpoint: string,
  schema: z.ZodType<T>,
): Promise<T> {
  const response = await fetch(`${WEATHER_API_URL}/${endpoint}`, {
    cache: 'no-store',
  });
  let payload: unknown;

  try {
    payload = await response.json();
  } catch {
    payload = null;
  }

  if (!response.ok) {
    const message =
      typeof payload === 'object' &&
      payload !== null &&
      'error' in payload &&
      typeof payload.error === 'string'
        ? payload.error
        : `Weather API request failed (${response.status})`;
    throw new WeatherApiError(message, response.status);
  }

  const parsed = schema.safeParse(payload);
  if (!parsed.success) {
    const details = parsed.error.issues
      .map((issue) => `${issue.path.join('.') || 'response'}: ${issue.message}`)
      .join('; ');
    throw new WeatherApiError(`Invalid ${endpoint} weather data: ${details}`);
  }

  return parsed.data;
}

export const getCurrentWeather = (): Promise<CurrentWeatherResponse> =>
  fetchWeather('current', currentWeatherSchema);

export const getDailyWeather = (): Promise<DailyWeatherResponse> =>
  fetchWeather('daily', dailyWeatherSchema);

export const getHourlyWeather = (): Promise<HourlyWeatherResponse> =>
  fetchWeather('hourly', hourlyWeatherSchema);
