import type { Tables } from '@/app/types/supabase';

type ProfileRow = Tables<'profile'>;

export type Profile = Omit<ProfileRow, 'pk'> & {
  id: ProfileRow['pk'];
};

export type ProfileInput = Pick<Profile, 'name'>;
