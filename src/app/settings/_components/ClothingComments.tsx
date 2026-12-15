'use client';

import { useState } from 'react';
import {
  createClothingComment,
  deleteClothingComment,
  getClothingComments,
  type ClothingComment,
  updateClothingComment,
} from '@/app/data/clothingCommentsApi';
import ClothingCommentForm from './clothing-comments/ClothingCommentForm';
import ClothingCommentItem from './clothing-comments/ClothingCommentItem';

export default function ClothingComments({
  clothingId,
}: {
  clothingId: number;
}) {
  const [comments, setComments] = useState<ClothingComment[]>([]);
  const [isOpen, setIsOpen] = useState(false);
  const [loaded, setLoaded] = useState(false);
  const [loading, setLoading] = useState(false);
  const [editingCommentId, setEditingCommentId] = useState<number | null>(null);
  const [error, setError] = useState('');
  const sectionId = `clothing-comments-${clothingId}`;

  async function loadComments() {
    setLoading(true);
    setError('');
    try {
      setComments(await getClothingComments(clothingId));
      setLoaded(true);
    } catch (loadError) {
      setError(
        loadError instanceof Error
          ? loadError.message
          : 'Kommentarerna kunde inte hämtas.',
      );
    } finally {
      setLoading(false);
    }
  }

  function toggleComments() {
    const shouldOpen = !isOpen;
    setIsOpen(shouldOpen);
    if (shouldOpen && !loaded && !loading) void loadComments();
  }

  async function createComment(content: string) {
    const comment = await createClothingComment(clothingId, content);
    setComments((current) => [...current, comment]);
    setLoaded(true);
  }

  async function updateComment(commentId: number, content: string) {
    const updated = await updateClothingComment(
      clothingId,
      commentId,
      content,
    );
    setComments((current) =>
      current.map((comment) =>
        comment.id === commentId ? updated : comment,
      ),
    );
    setEditingCommentId(null);
  }

  async function removeComment(commentId: number) {
    await deleteClothingComment(clothingId, commentId);
    setComments((current) =>
      current.filter((comment) => comment.id !== commentId),
    );
  }

  return (
    <section className='mx-4 mb-4 rounded-xl border border-theme-600 bg-theme-800 p-4'>
      <button
        type='button'
        className='font-semibold underline underline-offset-4'
        aria-expanded={isOpen}
        aria-controls={sectionId}
        onClick={toggleComments}
      >
        {isOpen
          ? 'Dölj kommentarer'
          : `Visa kommentarer${loaded ? ` (${comments.length})` : ''}`}
      </button>

      {error && (
        <p className='mt-2 text-red-300' role='alert'>
          {error}
        </p>
      )}

      {isOpen && (
        <div id={sectionId} className='mt-4'>
          <h4 className='text-lg font-semibold'>Kommentarer</h4>
          {loading && <p className='mt-2'>Hämtar kommentarer…</p>}
          {!loading && loaded && comments.length === 0 && (
            <p className='mt-2'>Inga kommentarer ännu.</p>
          )}
          {comments.length > 0 && (
            <ul className='mt-3 space-y-3'>
              {comments.map((comment) => (
                <ClothingCommentItem
                  key={comment.id}
                  comment={comment}
                  formId={`${sectionId}-edit-${comment.id}`}
                  isEditing={editingCommentId === comment.id}
                  onStartEdit={() => {
                    setError('');
                    setEditingCommentId(comment.id);
                  }}
                  onCancelEdit={() => setEditingCommentId(null)}
                  onSaveEdit={(content) =>
                    updateComment(comment.id, content)
                  }
                  onDelete={removeComment}
                />
              ))}
            </ul>
          )}

          {editingCommentId === null && (
            <ClothingCommentForm
              id={`${sectionId}-input`}
              label='Skriv en kommentar'
              submitLabel='Skicka kommentar'
              submittingLabel='Skickar…'
              onSubmit={createComment}
            />
          )}
        </div>
      )}
    </section>
  );
}
