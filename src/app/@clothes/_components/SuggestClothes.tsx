import ClothesCard from '@/app/@clothes/_components/ClothesCard';
import { getAllClothes } from '@/app/data/clothesApi';
import { getWeatherCondition } from '@/app/utils/weatherUtils';
import { filterClothes } from './filterClothes';

interface SuggestClothesProps {
  temperature: number | null;
  precipitationProbability: number | null;
  rain: number | null;
}

export default async function SuggestClothes({
  temperature,
  precipitationProbability,
  rain,
}: SuggestClothesProps) {
  const condition = getWeatherCondition(precipitationProbability, rain);
  const inventory = await getAllClothes();
  const clothes =
    temperature === null ? [] : filterClothes(temperature, condition, inventory);

  return (
    <>
      <h2 className='text-3xl m-5'>Föreslagna kläder:</h2>
      <ul>
        {clothes.map((item, i) => (
          <ClothesCard key={i} item={item.name} />
        ))}
      </ul>
    </>
  );
}
