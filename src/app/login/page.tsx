import LoginForm from './LoginForm';

export default function LoginPage() {
  return (
    <main className='w-full max-w-md mx-auto px-4 py-10'>
      <section className='bg-theme-900 rounded-3xl border border-theme-700 p-6 shadow-xl'>
        <h1 className='text-2xl font-semibold text-white mb-6'>Logga in</h1>
        <LoginForm />
      </section>
    </main>
  );
}
