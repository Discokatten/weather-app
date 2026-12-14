export function createFixedWindowLimiter(limit: number, windowMs: number) {
  let windowStartedAt = 0;
  let requestCount = 0;

  return (now = Date.now()) => {
    if (now - windowStartedAt >= windowMs) {
      windowStartedAt = now;
      requestCount = 0;
    }

    if (requestCount >= limit) {
      return false;
    }

    requestCount += 1;
    return true;
  };
}
