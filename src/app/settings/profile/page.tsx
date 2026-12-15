import { EditProfile } from '../_components/EditProfile';
import Header from '@/app/components/Header';
import {
  getCurrentProfileForCurrentUser,
  getFamilyJoinRequestsForCurrentUser,
  getFamilyOverviewForCurrentUser,
} from '@/app/data/profilesServerApi';
import AddFamilyMemberForm from '../_components/AddFamilyMemberForm';
import FamilyJoinRequests from '../_components/FamilyJoinRequests';
import JoinFamilyForm from '../_components/JoinFamilyForm';

export default async function Profile() {
  const profile = await getCurrentProfileForCurrentUser();
  const family = profile?.family_id
    ? await getFamilyOverviewForCurrentUser(profile.family_id)
    : null;
  const role = family?.members.find(
    (member) => member.user_id === profile?.user_id,
  )?.member_role;
  const joinRequests =
    profile?.family_id && role === 'owner'
      ? await getFamilyJoinRequestsForCurrentUser(profile.family_id)
      : [];

  return (
    <main className='w-full max-w-screen-2xl mx-auto px-4 py-10'>
      <article className='bg-theme-900 rounded-3xl border border-theme-700 p-6 shadow-xl'>
        <Header title='Profil' />
        <section className='mt-8'>
          <EditProfile profile={profile ?? undefined} />
        </section>
        <section className='mt-10'>
          <h2 className='text-3xl font-semibold'>Familj</h2>
          {role === 'owner' && profile?.family_id ? (
            <>
              <p className='mt-3'>
                Skapa en inbjudan för en verifierad e-postadress. Delar du
                länken kopplas personen till familjen direkt efter
                e-postbekräftelse. Om personen skriver in koden manuellt får du
                godkänna ansökan.
              </p>
              <AddFamilyMemberForm familyId={profile.family_id} />
              <FamilyJoinRequests
                familyId={profile.family_id}
                initialRequests={joinRequests}
              />
            </>
          ) : !profile?.family_id ? (
            <>
              <p className='mt-3'>
                Ange en familjekod för att skicka en förfrågan. Familjens owner
                behöver godkänna den.
              </p>
              <JoinFamilyForm />
            </>
          ) : (
            <p className='mt-3'>
              Kontot är redan kopplat till en familj. Endast konton utan
              familjetillhörighet kan begära att gå med i en annan.
            </p>
          )}
        </section>
      </article>
    </main>
  );
}
