import ClothesCard from '@/app/@clothes/_components/ClothesCard';
import { getClothingRecommendationsForCurrentUser } from '@/app/data/clothesServerApi';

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
  const clothes = await getClothingRecommendationsForCurrentUser(
    temperature,
    precipitationProbability,
    rain,
  );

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
