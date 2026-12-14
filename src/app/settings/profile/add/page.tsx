import { redirect } from 'next/navigation';
import { getCurrentProfileForCurrentUser } from '@/app/data/profilesServerApi';
import Header from '@/app/components/Header';
import AddFamilyMemberForm from '../../_components/AddFamilyMemberForm';

export default async function AddMemberPage() {
  const profile = await getCurrentProfileForCurrentUser();

  if (!profile?.family_id) {
    redirect('/settings');
  }

  return (
    <main className='w-full max-w-screen-2xl mx-auto px-4 py-10'>
      <article className='bg-theme-900 rounded-3xl border border-theme-700 p-6 shadow-xl'>
        <Header title='Profil' />
        <section className='mt-8'>
          <h2 className='text-3xl font-semibold'>Lägg till familjemedlem</h2>
          <AddFamilyMemberForm familyId={profile.family_id} />
        </section>
      </article>
    </main>
  );
}