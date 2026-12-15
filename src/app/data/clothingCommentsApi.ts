export interface ClothingComment {
  id: number;
  user_id: string;
  content: string;
  created_at: string;
  author_name: string;
  can_edit: boolean;
  can_delete: boolean;
}

function isClothingComment(value: unknown): value is ClothingComment {
  return (
    typeof value === 'object' &&
    value !== null &&
    'id' in value &&
    typeof value.id === 'number' &&
    Number.isInteger(value.id) &&
    'user_id' in value &&
    typeof value.user_id === 'string' &&
    'content' in value &&
    typeof value.content === 'string' &&
    'created_at' in value &&
    typeof value.created_at === 'string' &&
    'author_name' in value &&
    typeof value.author_name === 'string' &&
    'can_edit' in value &&
    typeof value.can_edit === 'boolean' &&
    'can_delete' in value &&
    typeof value.can_delete === 'boolean'
  );
}

async function errorFromResponse(response: Response): Promise<Error> {
  let message = `Kommentar kunde inte sparas eller hämtas (${response.status})`;
  try {
    const payload: unknown = await response.json();
    if (
      typeof payload === 'object' &&
      payload !== null &&
      'error' in payload &&
      typeof payload.error === 'string'
    ) {
      message = payload.error;
    }
  } catch {
    // Keep the status-based message for non-JSON API responses.
  }
  return new Error(message);
}

export async function getClothingComments(
  clothingId: number,
): Promise<ClothingComment[]> {
  const response = await fetch(`/api/clothes/${clothingId}/comments`, {
    cache: 'no-store',
  });
  if (!response.ok) throw await errorFromResponse(response);

  const payload: unknown = await response.json();
  if (
    typeof payload !== 'object' ||
    payload === null ||
    !('comments' in payload) ||
    !Array.isArray(payload.comments) ||
    !payload.comments.every(isClothingComment)
  ) {
    throw new Error('Kommentarerna kunde inte läsas.');
  }
  return payload.comments;
}

export async function createClothingComment(
  clothingId: number,
  content: string,
): Promise<ClothingComment> {
  const response = await fetch(`/api/clothes/${clothingId}/comments`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ content }),
  });
  if (!response.ok) throw await errorFromResponse(response);

  const payload: unknown = await response.json();
  if (
    typeof payload !== 'object' ||
    payload === null ||
    !('comment' in payload) ||
    !isClothingComment(payload.comment)
  ) {
    throw new Error('Kommentaren kunde inte läsas efter att den skickats.');
  }
  return payload.comment;
}

export async function updateClothingComment(
  clothingId: number,
  commentId: number,
  content: string,
): Promise<ClothingComment> {
  const response = await fetch(
    `/api/clothes/${clothingId}/comments/${commentId}`,
    {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ content }),
    },
  );
  if (!response.ok) throw await errorFromResponse(response);

  const payload: unknown = await response.json();
  if (
    typeof payload !== 'object' ||
    payload === null ||
    !('comment' in payload) ||
    !isClothingComment(payload.comment)
  ) {
    throw new Error('Kommentaren kunde inte läsas efter redigeringen.');
  }
  return payload.comment;
}

export async function deleteClothingComment(
  clothingId: number,
  commentId: number,
): Promise<void> {
  const response = await fetch(
    `/api/clothes/${clothingId}/comments/${commentId}`,
    { method: 'DELETE' },
  );
  if (!response.ok) throw await errorFromResponse(response);
}
