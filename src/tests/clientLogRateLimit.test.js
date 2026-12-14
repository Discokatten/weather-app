import { describe, expect, it } from 'vitest';
import { createFixedWindowLimiter } from '../app/lib/client-log-rate-limit';

describe('client log rate limit', () => {
  it('limits requests within a window and resets when it expires', () => {
    const allowRequest = createFixedWindowLimiter(2, 1000);

    expect(allowRequest(1000)).toBe(true);
    expect(allowRequest(1001)).toBe(true);
    expect(allowRequest(1999)).toBe(false);
    expect(allowRequest(2000)).toBe(true);
  });
});
