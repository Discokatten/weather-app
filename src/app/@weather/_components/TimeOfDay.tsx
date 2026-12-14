import { getHourlyWeather } from '@/app/data/weatherApi';
import { TIMEOFDAY } from '@/app/lib/consts';
import WeatherCard from '@/app/@weather/_components/WeatherCard';

export default async function TimeOfDay() {
  const weather = await getHourlyWeather();
  const hourly = weather.hourly;

  return hourly ? (
    <ul className='h-80 bg-theme-800 rounded-2xl p-3 mb-5 flex justify-around content-center'>
      {TIMEOFDAY.map((item, index) => {
        return (
          <div
            key={index}
            className='rounded-2xl h-50 w-50 p-2 content-center text-center'
          >
            <WeatherCard
              temp={hourly.temperature_2m[item.time]?.toFixed(1) ?? 'N/A'}
              code={hourly.weather_code[item.time] ?? null}
              feels={hourly.apparent_temperature[item.time]?.toFixed(1)}
              title={item.title}
            />
          </div>
        );
      })}
    </ul>
  ) : (
    <p>Något gick fel</p>
  );
}
