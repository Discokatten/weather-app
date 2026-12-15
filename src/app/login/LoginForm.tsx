'use client';

import Link from 'next/link';
import { zodResolver } from '@hookform/resolvers/zod';
import { useForm } from 'react-hook-form';
import { useEffect, useState } from 'react';
import { createClient } from '@/app/lib/supabase/client';
import { LoginFormValues, loginSchema } from '../lib/schemas/loginSchema';
import { reportClientError } from '../lib/client-logger';

export default function LoginForm() {
  const [registerHref, setRegisterHref] = useState('/register');
  const {
    register,
    handleSubmit,
    setError,
    clearErrors,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    mode: 'onTouched',
  });

  useEffect(() => {
    const nextPath = new URLSearchParams(window.location.search).get('next');
    if (!nextPath) return;

    const nextUrl = new URL(nextPath, window.location.origin);
    const inviteToken =
      nextUrl.origin === window.location.origin &&
      nextUrl.pathname === '/invite'
        ? nextUrl.searchParams.get('token')
        : null;
    if (inviteToken) {
      setRegisterHref(
        `/register?invite_token=${encodeURIComponent(inviteToken)}`,
      );
    }
  }, []);

  async function onSubmit({ email, password }: LoginFormValues) {
    clearErrors('root.server');
    try {
      const supabase = createClient();
      const { error } = await supabase.auth.signInWithPassword({
        email,
        password,
      });

      if (error) {
        reportClientError({
          event: 'login_failed',
          status: error.status,
          code: error.code,
        });
        setError('root.server', { type: 'server', message: error.message });
        return;
      }

      const activityResponse = await fetch('/auth/activity', {
        method: 'POST',
        credentials: 'same-origin',
      });
      if (!activityResponse.ok) {
        const { error: signOutError } = await supabase.auth.signOut();
        if (signOutError) throw signOutError;
        throw new Error('Kunde inte starta en säker session.');
      }

      const nextPath = new URLSearchParams(window.location.search).get('next');
      const nextUrl = nextPath
        ? new URL(nextPath, window.location.origin)
        : null;
      const destination =
        nextUrl?.origin === window.location.origin
          ? `${nextUrl.pathname}${nextUrl.search}${nextUrl.hash}`
          : '/settings';
      window.location.assign(destination);
    } catch (error) {
      reportClientError({
        event: 'login_flow_failed',
        errorName: error instanceof Error ? error.name : 'UnknownError',
      });
      setError('root.server', {
        type: 'server',
        message:
          error instanceof Error ? error.message : 'Inloggningen misslyckades.',
      });
    }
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
        {errors.email && (
          <p className='mt-1 text-red-300' id='email-error' role='alert'>
            {errors.email.message}
          </p>
        )}
      </div>
      <div>
        <label className='block text-white mb-1' htmlFor='password'>
          Lösenord
        </label>
        <input
          autoComplete='current-password'
          className='w-full rounded-lg border border-theme-600 bg-theme-800 px-3 py-2 text-white'
          id='password'
          aria-invalid={Boolean(errors.password)}
          aria-describedby={errors.password ? 'password-error' : undefined}
          type='password'
          {...register('password')}
        />
        {errors.password && (
          <p className='mt-1 text-red-300' id='password-error' role='alert'>
            {errors.password.message}
          </p>
        )}
      </div>
      {errors.root?.server && (
        <p className='text-red-300' role='alert'>
          {errors.root.server.message}
        </p>
      )}
      <button
        className='w-full rounded-lg bg-theme-blue-700 px-4 py-2 font-semibold text-white disabled:opacity-60'
        disabled={isSubmitting}
        type='submit'
      >
        {isSubmitting ? 'Loggar in…' : 'Logga in'}
      </button>
      <Link
        className='block text-center text-theme-200 hover:text-white'
        href='/'
      >
        Tillbaka
      </Link>
      <Link
        className='block text-center text-theme-200 hover:text-white'
        href={registerHref}
      >
        Skapa konto
      </Link>
    </form>
  );
}
