type ApiErrorsProps = {
  errors: readonly string[];
};

export default function ApiErrors({ errors }: ApiErrorsProps) {
  if (errors.length === 0) return null;

  return (
    <ul className='mt-2 space-y-2 text-lg text-red-400' role='alert'>
      {errors.map((error, index) => (
        <li key={`${index}-${error}`}>• {error}</li>
      ))}
    </ul>
  );
}
