'use client';

import { zodResolver } from '@hookform/resolvers/zod';
import Link from 'next/link';
import { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import { createClient } from '@/app/lib/supabase/client';
import {
  RegisterFormValues,
  registerSchema,
} from '../lib/schemas/registerUserSchema';

export default function RegisterForm() {
  const [successMessage, setSuccessMessage] = useState('');
  const [inviteToken, setInviteToken] = useState('');
  const {
    register,
    handleSubmit,
    setError,
    clearErrors,
    formState: { errors, isSubmitting },
  } = useForm<RegisterFormValues>({
    resolver: zodResolver(registerSchema),
    mode: 'onTouched',
  });

  useEffect(() => {
    const searchParams = new URLSearchParams(window.location.search);
    setInviteToken(searchParams.get('invite_token') ?? '');
    if (searchParams.has('error')) {
      setError('root.server', {
        type: 'server',
        message:
          'E-postbekräftelsen kunde inte slutföras. Begär en ny bekräftelselänk.',
      });
    }
  }, [setError]);

  async function onSubmit({
    email,
    firstName,
    lastName,
    password,
  }: RegisterFormValues) {
    clearErrors('root.server');
    setSuccessMessage('');

    try {
      const supabase = createClient();
      const callbackUrl = new URL('/auth/callback', window.location.origin);
      if (inviteToken) {
        callbackUrl.searchParams.set('invite_token', inviteToken);
      }
      const { data, error } = await supabase.auth.signUp({
        email,
        password,
        options: {
          emailRedirectTo: callbackUrl.toString(),
          data: {
            first_name: firstName,
            last_name: lastName,
            full_name: `${firstName} ${lastName}`,
            family_name: lastName,
          },
        },
      });

      if (error) {
        setError('root.server', { type: 'server', message: error.message });
        return;
      }

      if (data.session) {
        const activityResponse = await fetch('/auth/activity', {
          method: 'POST',
          credentials: 'same-origin',
        });
        if (!activityResponse.ok) {
          const { error: signOutError } = await supabase.auth.signOut();
          if (signOutError) throw signOutError;
          throw new Error('Kunde inte starta en säker session.');
        }

        const destination = inviteToken
          ? `/invite?token=${encodeURIComponent(inviteToken)}`
          : '/settings';
        window.location.assign(destination);
        return;
      }

      setSuccessMessage(
        'Kontot har skapats. Kontrollera din e-post för att bekräfta adressen.',
      );
    } catch (error) {
      setError('root.server', {
        type: 'server',
        message:
          error instanceof Error
            ? error.message
            : 'Registreringen misslyckades.',
      });
    }
  }

  function renderFieldError(field: keyof RegisterFormValues, id: string) {
    const message = errors[field]?.message;
    if (!message) return null;

    return (
      <p className='mt-1 text-red-300' id={id} role='alert'>
        {message}
      </p>
    );
  }

  return (
    <form className='space-y-4' onSubmit={handleSubmit(onSubmit)} noValidate>
      <div>
        <label className='block text-white mb-1' htmlFor='email'>
          E-post
        </label>
        <input
          autoComplete='email'
          className='w-full rounded-lg border border-theme-600 bg-theme-800 px-3 py-2 text-white'
          id='email'
          aria-invalid={Boolean(errors.email)}
          aria-describedby={errors.email ? 'email-error' : undefined}
          type='email'
          {...register('email')}
        />
        {renderFieldError('email', 'email-error')}
      </div>
      <div>
        <label className='block text-white mb-1' htmlFor='firstName'>
          Förnamn
        </label>
        <input
          autoComplete='given-name'
          className='w-full rounded-lg border border-theme-600 bg-theme-800 px-3 py-2 text-white'
          id='firstName'
          aria-invalid={Boolean(errors.firstName)}
          aria-describedby={errors.firstName ? 'firstName-error' : undefined}
          type='text'
          {...register('firstName')}
        />
        {renderFieldError('firstName', 'firstName-error')}
      </div>
      <div>
        <label className='block text-white mb-1' htmlFor='lastName'>
          Efternamn
        </label>
        <input
          autoComplete='family-name'
          className='w-full rounded-lg border border-theme-600 bg-theme-800 px-3 py-2 text-white'
          id='lastName'
          aria-invalid={Boolean(errors.lastName)}
          aria-describedby={errors.lastName ? 'lastName-error' : undefined}
          type='text'
          {...register('lastName')}
        />
        {renderFieldError('lastName', 'lastName-error')}
      </div>
      <div>
        <label className='block text-white mb-1' htmlFor='password'>
          Lösenord
        </label>
        <input
          autoComplete='new-password'
          className='w-full rounded-lg border border-theme-600 bg-theme-800 px-3 py-2 text-white'
          id='password'
          aria-invalid={Boolean(errors.password)}
          aria-describedby={errors.password ? 'password-error' : undefined}
          type='password'
          {...register('password')}
        />
        {renderFieldError('password', 'password-error')}
      </div>
      <div>
        <label className='block text-white mb-1' htmlFor='confirmPassword'>
          Bekräfta lösenord
        </label>
        <input
          autoComplete='new-password'
          className='w-full rounded-lg border border-theme-600 bg-theme-800 px-3 py-2 text-white'
          id='confirmPassword'
          aria-invalid={Boolean(errors.confirmPassword)}
          aria-describedby={
            errors.confirmPassword ? 'confirmPassword-error' : undefined
          }
          type='password'
          {...register('confirmPassword')}
        />
        {renderFieldError('confirmPassword', 'confirmPassword-error')}
      </div>
      {errors.root?.server && (
        <p className='text-red-300' role='alert'>
          {errors.root.server.message}
        </p>
      )}
      {successMessage && (
        <p className='text-green-300' role='status'>
          {successMessage}
        </p>
      )}
      <button
        className='w-full rounded-lg bg-theme-blue-700 px-4 py-2 font-semibold text-white disabled:opacity-60'
        disabled={isSubmitting}
        type='submit'
      >
        {isSubmitting ? 'Skapar konto…' : 'Skapa konto'}
      </button>
      <Link
        className='block text-center text-theme-200 hover:text-white'
        href={
          inviteToken
            ? `/login?next=${encodeURIComponent(`/invite?token=${inviteToken}`)}`
            : '/login'
        }
      >
        Har du redan ett konto? Logga in
      </Link>
    </form>
  );
}
