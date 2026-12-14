import { EditClothes } from '@/app/settings/_components/EditClothes';
import { getClothesByIdForCurrentUser } from '@/app/data/clothesServerApi';
import { ApiError } from '@/app/data/clothesApi';
import SettingsHeader from '@/app/components/Button';
import { notFound } from 'next/navigation';

export default async function EditPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id: rawId } = await params;
  const id = Number(rawId);
  if (!Number.isSafeInteger(id) || id < 1) notFound();

  const item = await getClothesByIdForCurrentUser(id).catch(
    (error: unknown) => {
      if (error instanceof ApiError && error.status === 404) notFound();
      throw error;
    },
  );

  return (
    <main className='w-full max-w-screen-2xl mx-auto px-4 py-10'>
      <section className='bg-theme-900 rounded-3xl border border-theme-700 p-6 shadow-xl'>
        <SettingsHeader title='Redigera plagg' />
        <div className='mt-8'>
          <EditClothes item={item} />
        </div>
      </section>
    </main>
  );
}
