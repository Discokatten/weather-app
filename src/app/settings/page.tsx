export const dynamic = 'force-dynamic';

import {
  getCurrentProfileForCurrentUser,
  getFamilyOverviewForCurrentUser,
} from '@/app/data/profilesServerApi';
import ClothesCard from '../@clothes/_components/ClothesCard';
import Button from '@/app/components/Button';
import Header from '../components/Header';
import ClothingComments from './_components/ClothingComments';

export default async function Settings() {
  const profile = await getCurrentProfileForCurrentUser();
  const family = profile?.family_id
    ? await getFamilyOverviewForCurrentUser(profile.family_id)
    : null;

  return (
    <main className='w-full max-w-screen-2xl mx-auto px-4 py-10'>
      <article className='bg-theme-900 rounded-3xl border border-theme-700 p-6 shadow-xl'>
        <Header title={'Inställningar'} />

        <section className='mt-10'>
          <h2 className='text-3xl font-semibold'>Min profil</h2>
          <div className='mt-6'>
            {profile && (
              <Button
                title={profile.name}
                label='Redigera'
                link='/settings/profile'
              ></Button>
            )}
            {!profile && (
              <Button
                label='Skapa profil'
                link='/settings/profile'
              />
            )}
          </div>
        </section>

        <section className='mt-12'>
          <h2 className='text-3xl font-semibold'>Familj</h2>
          {!family ? (
            <p className='mt-4'>Ingen familj är kopplad till profilen.</p>
          ) : (
            <>
              <h3 className='mt-6 text-xl font-semibold'>Familjemedlemmar</h3>
              {family.members.length ? (
                <ul className='mt-3 list-disc pl-6'>
                  {family.members.map((member) => (
                    <li key={member.user_id}>{member.name ?? 'Namn saknas'}</li>
                  ))}
                </ul>
              ) : (
                <p className='mt-3'>Inga familjemedlemmar hittades.</p>
              )}
              {family.members.some(
                (member) =>
                  member.user_id === profile?.user_id &&
                  member.member_role === 'owner',
              ) && (
                <div className='mt-6'>
                  <Button
                    label='Hantera familjen'
                    link='/settings/profile'
                  />
                </div>
              )}

              <h3 className='mt-8 text-xl font-semibold'>
                Kläder som delas i familjen
              </h3>
              {family.clothes.length ? (
                <div className='mt-3 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4'>
                  {family.clothes.map((item) => (
                    <div key={item.id}>
                      <ClothesCard item={item.name} detailedItem={item} />
                      <ClothingComments clothingId={item.id} />
                    </div>
                  ))}
                </div>
              ) : (
                <p className='mt-3'>Inga delade kläder hittades.</p>
              )}
              <div className='mt-6'>
                <Button label='Lägg till kläder' link='/settings/clothes' />
              </div>
            </>
          )}
        </section>
      </article>
    </main>
  );
}
