'use client';

import { useState } from 'react';
import { createFamilyInvite, FamilyApiError } from '@/app/data/familiesApi';

export default function AddFamilyMemberForm({
  familyId,
}: {
  familyId: string;
}) {
  const [email, setEmail] = useState('');
  const [inviteCode, setInviteCode] = useState('');
  const [inviteLink, setInviteLink] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [submitting, setSubmitting] = useState(false);

  async function onSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');
    setSuccess('');

    const normalizedEmail = email.trim();
    if (!normalizedEmail || !normalizedEmail.includes('@') || normalizedEmail.includes(' ')) {
      setError('Ange en giltig e-postadress.');
      return;
    }

    setSubmitting(true);
    try {
      const invite = await createFamilyInvite(familyId, normalizedEmail);
      setInviteCode(invite.invite_code);
      setInviteLink(
        `${window.location.origin}/invite?token=${encodeURIComponent(invite.invite_code)}`,
      );
      setSuccess(`Inbjudan skapad för ${normalizedEmail}.`);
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
        <label htmlFor='member-email' className='mb-2 block text-white'>
          E-postadress
        </label>
        <input
          id='member-email'
          type='email'
          autoComplete='email'
          required
          maxLength={254}
          value={email}
          onChange={(event) => {
            setEmail(event.target.value);
            setInviteCode('');
            setInviteLink('');
            setSuccess('');
          }}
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

      {inviteCode && (
        <>
          <div>
            <label htmlFor='invite-link' className='mb-2 block text-white'>
              Inbjudningslänk – direkt inträde
            </label>
            <input
              id='invite-link'
              type='url'
              readOnly
              value={inviteLink}
              onFocus={(event) => event.currentTarget.select()}
              className='w-full rounded-lg border border-theme-600 bg-theme-800 px-3 py-2 text-white'
            />
          </div>
          <div>
            <label htmlFor='invite-code' className='mb-2 block text-white'>
              Inbjudningskod – kräver ditt godkännande
            </label>
            <input
              id='invite-code'
              type='text'
              readOnly
              value={inviteCode}
              onFocus={(event) => event.currentTarget.select()}
              className='w-full rounded-lg border border-theme-600 bg-theme-800 px-3 py-2 font-mono text-white'
            />
          </div>
        </>
      )}

      <button
        type='submit'
        disabled={submitting}
        className='rounded-full bg-theme-blue-700 px-6 py-3 font-medium text-white transition hover:bg-theme-blue-500 disabled:bg-theme-300 disabled:text-gray-700'
      >
        {submitting
          ? 'Genererar...'
          : inviteCode
            ? 'Generera ny kod'
            : 'Generera inbjudningskod'}
      </button>
    </form>
  );
}
