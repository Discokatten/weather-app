'use client';

import { useState } from 'react';
import type { ClothingComment } from '@/app/data/clothingCommentsApi';
import ClothingCommentForm from './ClothingCommentForm';

interface ClothingCommentItemProps {
  comment: ClothingComment;
  formId: string;
  isEditing: boolean;
  onStartEdit: () => void;
  onCancelEdit: () => void;
  onSaveEdit: (content: string) => Promise<void>;
  onDelete: (commentId: number) => Promise<void>;
}

export default function ClothingCommentItem({
  comment,
  formId,
  isEditing,
  onStartEdit,
  onCancelEdit,
  onSaveEdit,
  onDelete,
}: ClothingCommentItemProps) {
  const [confirmingDelete, setConfirmingDelete] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState('');

  async function deleteComment() {
    setDeleting(true);
    setDeleteError('');
    try {
      await onDelete(comment.id);
      setConfirmingDelete(false);
    } catch (error) {
      setDeleteError(
        error instanceof Error
          ? error.message
          : 'Kommentaren kunde inte tas bort.',
      );
    } finally {
      setDeleting(false);
    }
  }

  return (
    <li className='rounded-lg border border-theme-600 p-3'>
      <div className='flex flex-wrap justify-between gap-2 text-sm'>
        <span className='font-semibold'>{comment.author_name}</span>
        <time dateTime={comment.created_at}>
          {new Date(comment.created_at).toLocaleString('sv-SE')}
        </time>
      </div>

      {isEditing ? (
        <ClothingCommentForm
          id={formId}
          initialContent={comment.content}
          label='Redigera kommentar'
          submitLabel='Spara ändringar'
          submittingLabel='Sparar…'
          onSubmit={onSaveEdit}
          onCancel={onCancelEdit}
        />
      ) : (
        <>
          <p className='mt-2 whitespace-pre-wrap break-words'>
            {comment.content}
          </p>
          <div className='mt-3 flex flex-wrap gap-3 text-sm'>
            {comment.can_edit && (
              <button
                type='button'
                className='underline underline-offset-4'
                onClick={onStartEdit}
              >
                Redigera
              </button>
            )}
            {comment.can_delete &&
              (confirmingDelete ? (
                <span
                  className='flex items-center gap-2'
                  role='group'
                  aria-label='Bekräfta borttagning'
                >
                  <span>Ta bort kommentaren?</span>
                  <button
                    type='button'
                    className='font-semibold text-red-300 underline underline-offset-4 disabled:opacity-60'
                    disabled={deleting}
                    onClick={() => void deleteComment()}
                  >
                    {deleting ? 'Tar bort…' : 'Ja, ta bort'}
                  </button>
                  <button
                    type='button'
                    className='underline underline-offset-4'
                    disabled={deleting}
                    onClick={() => setConfirmingDelete(false)}
                  >
                    Avbryt
                  </button>
                </span>
              ) : (
                <button
                  type='button'
                  className='text-red-300 underline underline-offset-4'
                  onClick={() => {
                    setConfirmingDelete(true);
                    onCancelEdit();
                  }}
                >
                  Ta bort
                </button>
              ))}
          </div>
        </>
      )}

      {deleteError && (
        <p className='mt-2 text-red-300' role='alert'>
          {deleteError}
        </p>
      )}
    </li>
  );
}
