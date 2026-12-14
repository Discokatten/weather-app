import type { Clothes } from '@/app/interfaces/clothesInterfaces';
import ClothesCard from '@/app/@clothes/_components/ClothesCard';
import { getAllClothes } from '../data/clothesApi';

export const dynamic = 'force-dynamic';

export default async function ClothesPage() {
  const clothes: Clothes[] = await getAllClothes();

  return (
    <section className='w-full max-w-screen-2xl mx-auto px-4 py-10'>
      <h1 className='mb-6 text-3xl font-semibold'>Alla kläder</h1>
      <div className='grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4'>
        {clothes.map((item) => (
          <ClothesCard
            key={item.id}
            item={item.name}
            detailedItem={item}
            canEdit={false}
          />
        ))}
      </div>
    </section>
  );
}
