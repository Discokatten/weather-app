'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { FamilyApiError, requestFamilyJoin } from '@/app/data/familiesApi';

export default function JoinFamilyForm() {
  const router = useRouter();
  const [code, setCode] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [submitting, setSubmitting] = useState(false);

  async function onSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');
    setSuccess('');

    if (!code.trim()) {
      setError('Ange en inbjudningskod.');
      return;
    }

    setSubmitting(true);
    try {
      await requestFamilyJoin(code.trim());
      setSuccess(
        'Förfrågan skickad. Familjens ägare måste godkänna den innan kontot kopplas.',
      );
      setCode('');
      router.refresh();
    } catch (caughtError) {
      setError(
        caughtError instanceof FamilyApiError
          ? caughtError.message
          : 'Kunde inte skicka förfrågan om att gå med i familjen.',
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={onSubmit} className='mt-6 max-w-xl space-y-5' noValidate>
      <div>
        <label htmlFor='join-family-code' className='mb-2 block text-white'>
          Inbjudningskod
        </label>
        <input
          id='join-family-code'
          type='text'
          maxLength={128}
          value={code}
          onChange={(event) => setCode(event.target.value)}
          className='w-full rounded-lg border border-theme-600 bg-theme-800 px-3 py-2 font-mono text-white'
          placeholder='Klistra in koden'
          autoCapitalize='none'
          autoCorrect='off'
        />
      </div>

      {error && (
        <p className='text-red-300' role='alert'>
          {error}
        </p>
      )}
      {success && (
        <p className='text-green-300' role='status'>
          {success}
        </p>
      )}

      <button
        type='submit'
        disabled={submitting}
        className='rounded-full bg-theme-blue-700 px-6 py-3 font-medium text-white transition hover:bg-theme-blue-500 disabled:bg-theme-300 disabled:text-gray-700'
      >
        {submitting ? 'Skickar...' : 'Begär att gå med'}
      </button>
    </form>
  );
}
