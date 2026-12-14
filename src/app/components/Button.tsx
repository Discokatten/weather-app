import Link from 'next/link';

interface ButtonProps {
  title?: string;
  label?: string;
  link?: string;
}

export default function Button({ title, label, link }: ButtonProps) {
  return (
    <div className='flex flex-col gap-4 md:flex-row md:items-center md:justify-between'>
      <div>
        <h1 className='text-white text-4xl font-semibold'>{title}</h1>
      </div>

      {link && label ? (
        <Link
          href={link}
          className='inline-flex items-center justify-center rounded-full bg-theme-blue-700 px-6 py-3 text-sm font-medium text-white transition hover:bg-theme-blue-500'
        >
          {label}
        </Link>
      ) : null}
    </div>
  );
}
