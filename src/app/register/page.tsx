import type { Metadata } from 'next';
import RegisterForm from './RegisterForm';

export const metadata: Metadata = { referrer: 'no-referrer' };

export default function RegisterPage() {
  return (
    <main className='w-full max-w-md mx-auto px-4 py-10'>
      <section className='bg-theme-900 rounded-3xl border border-theme-700 p-6 shadow-xl'>
        <h1 className='text-2xl font-semibold text-white mb-6'>Skapa konto</h1>
        <RegisterForm />
      </section>
    </main>
  );
}
