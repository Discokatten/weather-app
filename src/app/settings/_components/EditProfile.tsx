'use client';
import { useForm } from 'react-hook-form';
import { useRouter } from 'next/navigation';
import { useState } from 'react';
import { capitalize } from '@/app/utils/pageUtils';
import type { Profile, ProfileInput } from '@/app/interfaces/profileInterfaces';
import { ApiError, createProfile, updateProfile } from '@/app/data/profilesApi';
import ApiErrors from '@/app/components/ApiErrors';

export const EditProfile = ({ profile }: { profile?: Profile }) => {
  const router = useRouter();

  const [apiErrors, setApiErrors] = useState<string[]>([]);
  const [message, setMessage] = useState('');

  const userName = capitalize(profile?.name);

  const {
    register,
    handleSubmit,
    formState: { errors, isValid },
  } = useForm<ProfileInput>({
    mode: 'onChange',
    defaultValues: {
      name: userName,
    },
  });

  const onSubmit = async (data: ProfileInput) => {
    setApiErrors([]);
    setMessage('');

    try {
      if (profile?.id) {
        await updateProfile(profile.id, data);
      } else {
        await createProfile(data);
      }

      setMessage('Sparat!');
      router.refresh();
    } catch (error) {
      if (error instanceof ApiError) {
        setApiErrors(error.errors);
      } else {
        setApiErrors(['Något gick fel, försök igen']);
      }
    }
  };

  return (
    <div className='bg-theme-700 border max-w-150 border-theme-600 rounded-3xl p-2 text-white shadow-lg'>
      <form
        onSubmit={handleSubmit(onSubmit)}
        className='flex flex-col gap-4 p-4 text-lg'
      >
        <div>
          <label htmlFor='name' className='mb-2 block text-white'>
            Namn
          </label>
          <input
            className='w-full rounded-3xl border border-theme-600 bg-theme-800 p-3 text-2xl text-white placeholder:text-theme-300 focus:border-theme-blue-500 focus:outline-none focus:ring-2 focus:ring-theme-blue-500'
            type='text'
            id='name'
            placeholder='Namn'
            {...register('name', {
              required: true,
              minLength: 2,
              maxLength: 100,
            })}
          />
        </div>
        {errors.name && (
          <p className='text-theme-orange text-sm'>Namnet är obligatoriskt</p>
        )}

        <ApiErrors errors={apiErrors} />

        <div className='text-green-300 text-xl flex justify-center mt-5'>
          {message}
        </div>
        <button
          className='w-70 rounded-3xl mr-auto ml-auto bg-theme-blue-700 py-4 text-xl font-semibold transition hover:bg-theme-blue-500 disabled:bg-theme-300 disabled:text-gray-700'
          type='submit'
          disabled={!isValid}
        >
          Spara
        </button>
      </form>
    </div>
  );
};
