import { z } from 'zod';

const weatherNumber = z.number().nullable();

const locationSchema = {
  latitude: z.number(),
  longitude: z.number(),
  timezone: z.string(),
  utc_offset_seconds: z.number().int(),
};

export interface CurrentWeather {
  time: number;
  apparent_temperature: number | null;
  temperature_2m: number | null;
  weather_code: number | null;
  precipitation: number | null;
  rain: number | null;
  snowfall: number | null;
  wind_speed_10m: number | null;
  wind_gusts_10m: number | null;
  relative_humidity_2m: number | null;
}

export interface CurrentWeatherResponse {
  latitude: number;
  longitude: number;
  timezone: string;
  utc_offset_seconds: number;
  current: CurrentWeather;
}

export interface HourlyWeather {
  time: number[];
  apparent_temperature: (number | null)[];
  temperature_2m: (number | null)[];
  weather_code: (number | null)[];
  snowfall: (number | null)[];
  rain: (number | null)[];
  wind_speed_10m: (number | null)[];
}

export interface HourlyWeatherResponse {
  latitude: number;
  longitude: number;
  timezone: string;
  utc_offset_seconds: number;
  hourly: HourlyWeather;
}

export interface DailyWeather {
  time: number[];
  temperature_2m_mean: (number | null)[];
  weather_code: (number | null)[];
  precipitation_probability_max: (number | null)[];
  precipitation_hours: (number | null)[];
  rain_sum: (number | null)[];
  snowfall_sum: (number | null)[];
}

export interface DailyWeatherResponse {
  latitude: number;
  longitude: number;
  timezone: string;
  utc_offset_seconds: number;
  daily: DailyWeather;
}

export const currentWeatherSchema = z.object({
  ...locationSchema,
  current: z.object({
    time: z.number().int(),
    apparent_temperature: weatherNumber,
    temperature_2m: weatherNumber,
    weather_code: weatherNumber,
    precipitation: weatherNumber,
    rain: weatherNumber,
    snowfall: weatherNumber,
    wind_speed_10m: weatherNumber,
    wind_gusts_10m: weatherNumber,
    relative_humidity_2m: weatherNumber,
  }),
}) satisfies z.ZodType<CurrentWeatherResponse>;

export const hourlyWeatherSchema = z.object({
  ...locationSchema,
  hourly: z.object({
    time: z.array(z.number().int()),
    apparent_temperature: z.array(weatherNumber),
    temperature_2m: z.array(weatherNumber),
    weather_code: z.array(weatherNumber),
    snowfall: z.array(weatherNumber),
    rain: z.array(weatherNumber),
    wind_speed_10m: z.array(weatherNumber),
  }),
}) satisfies z.ZodType<HourlyWeatherResponse>;

export const dailyWeatherSchema = z.object({
  ...locationSchema,
  daily: z.object({
    time: z.array(z.number().int()),
    temperature_2m_mean: z.array(weatherNumber),
    weather_code: z.array(weatherNumber),
    precipitation_probability_max: z.array(weatherNumber),
    precipitation_hours: z.array(weatherNumber),
    rain_sum: z.array(weatherNumber),
    snowfall_sum: z.array(weatherNumber),
  }),
}) satisfies z.ZodType<DailyWeatherResponse>;
