'use client';

import { useForm } from 'react-hook-form';

interface CommentFormValues {
  content: string;
}

interface ClothingCommentFormProps {
  id: string;
  initialContent?: string;
  label: string;
  submitLabel: string;
  submittingLabel: string;
  onSubmit: (content: string) => Promise<void>;
  onCancel?: () => void;
}

export default function ClothingCommentForm({
  id,
  initialContent = '',
  label,
  submitLabel,
  submittingLabel,
  onSubmit,
  onCancel,
}: ClothingCommentFormProps) {
  const {
    register,
    handleSubmit,
    reset,
    setError,
    clearErrors,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<CommentFormValues>({
    defaultValues: { content: initialContent },
    mode: 'onTouched',
  });
  const content = watch('content', '');
  const contentError = errors.content?.message;

  async function submit({ content: draft }: CommentFormValues) {
    clearErrors('root.server');
    try {
      await onSubmit(draft.trim());
      reset({ content: '' });
    } catch (error) {
      setError('root.server', {
        type: 'server',
        message:
          error instanceof Error
            ? error.message
            : 'Kommentaren kunde inte sparas.',
      });
    }
  }

  return (
    <form className='mt-3 space-y-3' onSubmit={handleSubmit(submit)} noValidate>
      <label className='mb-1 block text-white' htmlFor={id}>
        {label}
      </label>
      <textarea
        id={id}
        aria-invalid={Boolean(contentError)}
        aria-describedby={contentError ? `${id}-error` : undefined}
        className='w-full rounded-lg border border-theme-600 bg-theme-800 px-3 py-2 text-white'
        maxLength={500}
        rows={3}
        {...register('content', {
          required: 'Skriv en kommentar.',
          validate: (value) =>
            value.trim().length > 0 || 'Kommentaren kan inte vara tom.',
          maxLength: {
            value: 500,
            message: 'Kommentaren får vara högst 500 tecken.',
          },
        })}
      />
      <p className='text-sm text-theme-300'>{content.length}/500</p>
      {contentError && (
        <p
          className='mt-1 text-red-300'
          id={`${id}-error`}
          role='alert'
        >
          {contentError}
        </p>
      )}
      {errors.root?.server && (
        <p className='text-red-300' role='alert'>
          {errors.root.server.message}
        </p>
      )}
      <div className='flex flex-wrap gap-3'>
        <button
          className='rounded-lg bg-theme-blue-700 px-4 py-2 font-semibold text-white disabled:opacity-60'
          disabled={isSubmitting}
          type='submit'
        >
          {isSubmitting ? submittingLabel : submitLabel}
        </button>
        {onCancel && (
          <button
            className='rounded-lg border border-theme-600 px-4 py-2 text-white disabled:opacity-60'
            disabled={isSubmitting}
            onClick={onCancel}
            type='button'
          >
            Avbryt
          </button>
        )}
      </div>
    </form>
  );
}
