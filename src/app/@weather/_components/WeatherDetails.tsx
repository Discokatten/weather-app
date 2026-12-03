import { getCurrentWeather } from '@/app/data/weatherApi';
import { formatDigits } from '@/app/utils/weatherUtils';

export default async function WeatherDetails() {
  const weather = await getCurrentWeather();
  const current = weather.current;

  return (
    <ul className='h-60 flex justify-around wrap md:w-250'>
      {/* Apparent temperature */}
      {weather.current.apparent_temperature && (
        <li className='bg-theme-800 rounded-2xl md:h-50 md:w-40 content-center text-center'>
          <p className='mb-2 text-2xl'>Känns som:</p>
          <p className='mb-2 text-xl'>
            {formatDigits(current.apparent_temperature, 1)}
            {current.apparent_temperature !== null && ' °C'}
          </p>
        </li>
      )}

      {/* Relative humidity */}
      {weather.current.apparent_temperature && (
        <li className='bg-theme-800 rounded-2xl md:h-50 md:w-40 content-center text-center'>
          <p className='mb-2 text-2xl'>Luftfuktighet</p>
          <p className='mb-2 text-xl'>
            {formatDigits(current.relative_humidity_2m)}
            {current.relative_humidity_2m !== null && '%'}
          </p>
        </li>
      )}

      {/* Windspeed */}
      {weather.current.wind_speed_10m && (
        <li className='bg-theme-800 rounded-2xl md:h-50 md:w-40 content-center text-center'>
          <p className='mb-2 text-2xl'>Vind</p>
          <p className='mb-2 text-xl'>
            {formatDigits(current.wind_speed_10m, 1)}
            {current.wind_speed_10m !== null && ' m/s'}
          </p>
        </li>
      )}

      {/* Precipitation probability */}
      {weather.current.precipitation && (
        <li className='bg-theme-800 rounded-2xl md:h-50 md:w-40 content-center text-center'>
          <p className='mb-2 text-2xl'>Förväntad nederbörd</p>
          <p className='mb-2 text-xl'>
            {formatDigits(current.precipitation, 1)}
            {current.precipitation !== null && ' mm'}
          </p>
        </li>
      )}
    </ul>
  );
}
