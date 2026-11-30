import { EditClothes } from '@/app/settings/_components/EditClothes';
import Header from '@/app/components/Header';

export default function Add() {
  return (
    <main className='w-full max-w-screen-2xl mx-auto px-4 py-10'>
      <section className='bg-theme-900 rounded-3xl border border-theme-700 p-6 shadow-xl'>
        <Header title='Kläder' />
        <div className='mt-8'>
          <EditClothes />
        </div>
      </section>
    </main>
  );
}
