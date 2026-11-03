export const capitalize = (value?: string) =>
  value ? value.charAt(0).toUpperCase() + value.slice(1) : value;

export const formatDate = (
  time: string | number | Date,
  format: 'full' | 'weekday' = 'full',
  timeZone = 'UTC',
) => {
  const date = new Date(time);
  const weekday = date.toLocaleString('sv-SE', {
    weekday: 'long',
    timeZone,
  });
  const capitalized = capitalize(weekday);

  if (format === 'weekday') return capitalized;

  const rest = date.toLocaleString('sv-SE', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    timeZone,
  });

  return `${capitalized}, ${rest}`;
};
