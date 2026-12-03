import WeatherAnimation from '@/app/components/WeatherAnimation';
import { formatDate } from '@/app/utils/pageUtils';
import { getCurrentWeather } from '@/app/data/weatherApi';

export default async function WeatherWidget() {
  const weather = await getCurrentWeather();
  const current = weather.current;
  const location = 'Stockholm, Sverige';
  const date = formatDate(current.time * 1000, 'full', weather.timezone);

  return (
    <section className='flex bg-[url(/hero.svg)] bg-no-repeat bg-cover bg-center mb-5 rounded-2xl h-77 md:max-w-240'>
      {/* Get animation for current weather */}
      {weather.current ? (
        <>
          <div className='mr-0 ml-auto'>
            {current.weather_code !== null && (
              <WeatherAnimation weatherCode={String(current.weather_code)} />
            )}
          </div>
          <div className='content-center text-center mr-auto ml-0'>
            {/* Show temperature */}
            <h2 className=' text-2xl sm:text-7xl'>
              {current.temperature_2m === null
                ? 'N/A'
                : current.temperature_2m.toFixed(1)}
              {current.temperature_2m !== null && ' °C'}
            </h2>
            {/* Show location */}
            <h2 className='m-2 sm:text-xl'>{location}</h2>
            {/* Show date and time */}
            {date && <h3 className='m-2'>{date}</h3>}
          </div>
        </>
      ) : (
        <p>Något gick fel</p>
      )}
    </section>
  );
}
