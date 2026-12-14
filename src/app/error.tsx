'use client';

export default function Error({
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <main
      className='mx-auto mt-10 max-w-2xl rounded-3xl border border-theme-600 bg-theme-800 p-8 text-center text-white'
      role='alert'
    >
      <p>Sidan kunde inte laddas just nu. Försök igen om en stund.</p>
      <button
        className='mt-5 rounded-3xl bg-theme-blue-700 px-5 py-3 font-semibold hover:bg-theme-blue-500'
        onClick={reset}
        type='button'
      >
        Försök igen
      </button>
    </main>
  );
}
