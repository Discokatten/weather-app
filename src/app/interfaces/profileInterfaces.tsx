import type { Tables } from '@/app/types/supabase';

type ProfileRow = Tables<'profile'>;

export type Profile = Pick<ProfileRow, 'name'> & {
  id: ProfileRow['pk'];
};
