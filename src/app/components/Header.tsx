interface HeaderProps {
  title: 'Inställningar' | 'Profil' | 'Kläder';
}

export default function Header({ title }: HeaderProps) {
  return (
    <div className='flex flex-col gap-4 md:flex-row md:items-center md:justify-between'>
      <div>
        <h1 className='text-theme-orange uppercase tracking-[0.3em] text-sm'>
          {title}
        </h1>
      </div>
    </div>
  );
}
