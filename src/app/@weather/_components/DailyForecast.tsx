import { getDailyWeather } from '@/app/data/weatherApi';
import WeatherCard from '@/app/@weather/_components/WeatherCard';
import { formatDate } from '@/app/utils/pageUtils';
export default async function DailyForecast() {
  const weather = await getDailyWeather();
  const forecast = weather.daily;

  return (
    <ul className='h-72 flex justify-between wrap md:w-250 content-center'>
      {forecast.time.map((time, index) => (
        <WeatherCard
          key={time}
          day={formatDate(time * 1000, 'weekday', weather.timezone)}
          temp={forecast.temperature_2m_mean[index]?.toFixed(1) ?? 'N/A'}
          code={forecast.weather_code[index] ?? null}
        />
      ))}
    </ul>
  );
}
