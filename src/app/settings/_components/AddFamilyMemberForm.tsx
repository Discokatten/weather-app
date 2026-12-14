'use client';

import { useState } from 'react';
import { createFamilyInvite, FamilyApiError } from '@/app/data/familiesApi';

export default function AddFamilyMemberForm({
  familyId,
}: {
  familyId: string;
}) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [submitting, setSubmitting] = useState(false);

  async function onSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');
    setSuccess('');

    if (name.trim().length < 2) {
      setError('Ange ett namn.');
      return;
    }

    if (!email.trim() || !email.includes('@')) {
      setError('Ange en giltig e-postadress.');
      return;
    }

    setSubmitting(true);
    try {
      await createFamilyInvite(familyId, email.trim());
      setSuccess(`Inbjudan skickad till ${name.trim()} på ${email.trim()}.`);
      setName('');
      setEmail('');
    } catch (caughtError) {
      setError(
        caughtError instanceof FamilyApiError
          ? caughtError.message
          : 'Kunde inte skicka inbjudan.',
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={onSubmit} className='mt-6 max-w-xl space-y-5' noValidate>
      <div>
        <label htmlFor='member-name' className='mb-2 block text-white'>
          Namn
        </label>
        <input
          id='member-name'
          type='text'
          autoComplete='name'
          value={name}
          onChange={(event) => setName(event.target.value)}
          className='w-full rounded-lg border border-theme-600 bg-theme-800 px-3 py-2 text-white'
          placeholder='Namn'
          maxLength={99}
        />
      </div>

      <div>
        <label htmlFor='member-email' className='mb-2 block text-white'>
          E-postadress
        </label>
        <input
          id='member-email'
          type='email'
          autoComplete='email'
          value={email}
          onChange={(event) => setEmail(event.target.value)}
          className='w-full rounded-lg border border-theme-600 bg-theme-800 px-3 py-2 text-white'
          placeholder='namn@example.se'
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
        {submitting ? 'Skickar...' : 'Skicka inbjudan'}
      </button>
    </form>
  );
}
