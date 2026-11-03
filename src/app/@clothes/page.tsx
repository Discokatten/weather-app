import WeatherAnimation from '@/app/components/WeatherAnimation';
import SuggestClothes from './_components/SuggestClothes';
import { getDailyWeather } from '@/app/data/weatherApi';

export default async function RenderClothes() {
  const { daily } = await getDailyWeather();
  const temperature = daily.temperature_2m_mean[0] ?? null;
  const precipitationProbability =
    daily.precipitation_probability_max[0] ?? null;
  const precipitationHours = daily.precipitation_hours[0] ?? null;
  const rain = daily.rain_sum[0] ?? null;
  const weatherCode = daily.weather_code[0] ?? null;

  return (
    <div className='bg-theme-800 rounded-2xl md:w-100 mb-2'>
      <SuggestClothes
        temperature={temperature}
        precipitationProbability={precipitationProbability}
        rain={rain}
      />
      <ul className='bg-theme-700 border border-theme-600 rounded-2xl content-center text-center p-3 m-4'>
        <li>
          Medeltemperatur: {temperature?.toFixed(1) ?? 'N/A'}
          {temperature !== null && ' °C'}
        </li>
        <li>
          Risk för nederbörd: {precipitationProbability?.toFixed(0) ?? 'N/A'}
          {precipitationProbability !== null && '%'}
        </li>
        <li>
          Under {precipitationHours?.toFixed(0) ?? 'N/A'}
          {precipitationHours !== null && ' timmar'}
        </li>
        {weatherCode !== null && (
          <WeatherAnimation weatherCode={weatherCode.toString()} />
        )}
      </ul>
    </div>
  );
}
