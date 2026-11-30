'use client';
import { Settings, ChevronDown } from 'lucide-react';
import Link from 'next/link';
import { useEffect, useRef, useState } from 'react';
import { createClient } from '@/app/lib/supabase/client';

export default function Menu() {
  const [open, setOpen] = useState(false);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [authError, setAuthError] = useState('');
  const menuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const supabase = createClient();
    let active = true;

    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange((_event, session) => {
      setIsAuthenticated(Boolean(session?.user));
      setAuthError('');
    });

    void supabase.auth
      .getUser()
      .then(({ data, error }) => {
        if (error) throw error;
        if (active) setIsAuthenticated(Boolean(data.user));
      })
      .catch((error: unknown) => {
        if (!active) return;
        setAuthError(
          error instanceof Error
            ? error.message
            : 'Kunde inte kontrollera inloggningsstatus.',
        );
        setIsAuthenticated(false);
      });

    const handleClickOutside = (event: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
        setOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
      active = false;
      subscription.unsubscribe();
    };
  }, []);

  return (
    <div className='relative' ref={menuRef}>
      <button
        className='bg-theme-800 rounded-lg p-2 text-white flex gap-2 items-center text-sm md:text-base'
        onClick={() => setOpen((prev) => !prev)}
        type='button'
      >
        <Settings className='h-5 w-5' />
        Meny
        <ChevronDown
          className={`h-5 w-5 transition-transform ${open ? 'rotate-180' : ''}`}
        />
      </button>
      {open && (
        <div className='absolute right-0 mt-2 w-48 rounded-xl border border-theme-700 bg-theme-900 p-2 shadow-lg'>
          {authError && (
            <p className='px-3 py-2 text-sm text-red-300' role='alert'>
              {authError}
            </p>
          )}
          {!isAuthenticated && (
            <Link
              href='/login'
              className='block rounded-md px-3 py-2 text-white hover:bg-theme-800'
              onClick={() => setOpen(false)}
            >
              Logga in
            </Link>
          )}
          <Link
            href='/clothes'
            className='block rounded-md px-3 py-2 text-white hover:bg-theme-800'
            onClick={() => setOpen(false)}
          >
            Alla kläder
          </Link>
          {isAuthenticated && (
            <>
              <Link
                href='/settings'
                className='block rounded-md px-3 py-2 text-white hover:bg-theme-800'
                onClick={() => setOpen(false)}
              >
                Inställningar
              </Link>
              <form action='/auth/logout' method='post'>
                <button
                  className='block w-full rounded-md px-3 py-2 text-left text-white hover:bg-theme-800'
                  type='submit'
                >
                  Logga ut
                </button>
              </form>
            </>
          )}
        </div>
      )}
    </div>
  );
}
