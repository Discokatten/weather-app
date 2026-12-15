import { afterEach, describe, expect, it, vi } from 'vitest';
import {
  createClothingComment,
  deleteClothingComment,
  getClothingComments,
  updateClothingComment,
} from '../app/data/clothingCommentsApi';

const comment = {
  id: 17,
  user_id: 'user-1',
  content: 'Looks warm!',
  created_at: '2026-12-14T12:00:00+00:00',
  author_name: 'Nora',
  can_edit: true,
  can_delete: true,
};

function jsonResponse(payload, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: vi.fn().mockResolvedValue(payload),
  };
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('clothing comment API', () => {
  it('loads comments without caching', async () => {
    const fetch = vi.fn().mockResolvedValue(jsonResponse({ comments: [comment] }));
    vi.stubGlobal('fetch', fetch);

    await expect(getClothingComments(42)).resolves.toEqual([comment]);
    expect(fetch).toHaveBeenCalledWith('/api/clothes/42/comments', {
      cache: 'no-store',
    });
  });

  it('rejects malformed comment responses', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        jsonResponse({ comments: [{ id: 17, content: 'Missing fields' }] }),
      ),
    );

    await expect(getClothingComments(42)).rejects.toThrow(
      'Kommentarerna kunde inte läsas.',
    );
  });

  it('creates a comment using the expected JSON request', async () => {
    const fetch = vi
      .fn()
      .mockResolvedValue(jsonResponse({ comment }));
    vi.stubGlobal('fetch', fetch);

    await expect(createClothingComment(42, 'Looks warm!')).resolves.toEqual(
      comment,
    );
    expect(fetch).toHaveBeenCalledWith('/api/clothes/42/comments', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ content: 'Looks warm!' }),
    });
  });

  it('updates a comment using PATCH', async () => {
    const updatedComment = { ...comment, content: 'Updated text' };
    const fetch = vi
      .fn()
      .mockResolvedValue(jsonResponse({ comment: updatedComment }));
    vi.stubGlobal('fetch', fetch);

    await expect(
      updateClothingComment(42, 17, 'Updated text'),
    ).resolves.toEqual(updatedComment);
    expect(fetch).toHaveBeenCalledWith('/api/clothes/42/comments/17', {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ content: 'Updated text' }),
    });
  });

  it('deletes a comment without attempting to parse a response body', async () => {
    const response = {
      ok: true,
      status: 204,
      json: vi.fn(),
    };
    const fetch = vi.fn().mockResolvedValue(response);
    vi.stubGlobal('fetch', fetch);

    await expect(deleteClothingComment(42, 17)).resolves.toBeUndefined();
    expect(fetch).toHaveBeenCalledWith('/api/clothes/42/comments/17', {
      method: 'DELETE',
    });
    expect(response.json).not.toHaveBeenCalled();
  });

  it('surfaces the API error message', async () => {
    vi.stubGlobal(
      'fetch',
      vi
        .fn()
        .mockResolvedValue(jsonResponse({ error: 'Family owner required' }, 403)),
    );

    await expect(deleteClothingComment(42, 17)).rejects.toThrow(
      'Family owner required',
    );
  });
});
