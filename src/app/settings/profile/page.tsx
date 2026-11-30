import { EditProfile } from '../_components/EditProfile';
import Header from '@/app/components/Header';
import { getCurrentProfileForCurrentUser } from '@/app/data/profilesServerApi';

export default async function Profile() {
  const profile = await getCurrentProfileForCurrentUser();

  return (
    <main className='w-full max-w-screen-2xl mx-auto px-4 py-10'>
      <article className='bg-theme-900 rounded-3xl border border-theme-700 p-6 shadow-xl'>
        <Header title='Profil' />
        <section className='mt-8'>
          {profile ? (
            <EditProfile profile={profile} />
          ) : (
            <p>Ingen profil hittades.</p>
          )}
        </section>
      </article>
    </main>
  );
}
