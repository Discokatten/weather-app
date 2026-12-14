import type {
  ValidSeasons,
  ValidWeather,
} from '@/app/interfaces/clothesInterfaces';

export const getWeatherCondition = (
  precipitationProb: number | null | undefined,
  rain: number | null | undefined,
): ValidWeather | undefined => {
  if (precipitationProb == null || rain == null) return undefined;
  return precipitationProb > 50 ? (rain > 1 ? 'rain' : 'snow') : undefined;
};

export const getSeason = (temp: number): ValidSeasons | '' => {
  if (temp === undefined || temp === null || Number.isNaN(temp)) return '';
  return temp <= 0
    ? 'winter'
    : temp < 10
      ? 'autumn'
      : temp < 20
        ? 'spring'
        : 'summer';
};
export const formatDigits = (value: number | null, digits = 0) => {
  return value === null ? 'N/A' : value.toFixed(digits);
};
