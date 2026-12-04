export function useApiError() {
  function message(error: any): string {
    throw new Error('TODO: 429 -> "Try again in N seconds" from Retry-After; 503/504 -> "This game is slow or not running"; else the gateway message')
  }
  return { message }
}
