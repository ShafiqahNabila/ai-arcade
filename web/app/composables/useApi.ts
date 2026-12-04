export class ApiError extends Error {
  status: number
  retryAfter: number | null

  constructor(status: number, message: string, retryAfter: number | null = null) {
    super(message)
    this.status = status
    this.retryAfter = retryAfter
  }
}

function friendly(status: number, data: any, retryAfter: number | null): string {
  if (status === 0) return 'Cannot reach the arcade. Is it running?'
  if (status === 429) {
    return retryAfter ? `Too many tries. Try again in ${retryAfter} seconds.` : 'Too many tries. Please wait a moment.'
  }
  const message = data && typeof data.message === 'string' ? data.message : ''
  if (message) return message
  if (status === 503) return 'This game is not running right now.'
  if (status === 504) return 'The game is slow right now. Please try again.'
  if (status >= 500) return 'Something went wrong. Please try again.'
  return 'That did not work. Please try again.'
}

function retryAfterOf(headers: Headers | undefined): number | null {
  const value = headers?.get?.('retry-after')
  return value ? Number.parseInt(value, 10) || null : null
}

export function toApiError(error: any): ApiError {
  if (error instanceof ApiError) return error
  const response = error?.response
  const status = response?.status ?? 0
  const retryAfter = retryAfterOf(response?.headers)
  return new ApiError(status, friendly(status, error?.data ?? response?._data, retryAfter), retryAfter)
}

export async function refreshSession(): Promise<boolean> {
  try {
    await $fetch('/api/auth/refresh', { method: 'POST' })
    return true
  } catch {
    return false
  }
}

async function signedOut() {
  useState('player').value = null
  await navigateTo('/login')
}

export async function api<T = any>(
  path: string,
  options: { method?: 'GET' | 'POST'; body?: any } = {},
  retried = false,
): Promise<T> {
  const method = options.method ?? (options.body !== undefined ? 'POST' : 'GET')
  try {
    return await $fetch<T>(path, { method, body: method === 'POST' ? (options.body ?? {}) : undefined })
  } catch (error: any) {
    if (error?.response?.status === 401 && !retried && !path.startsWith('/api/auth/')) {
      if (await refreshSession()) return api<T>(path, options, true)
      await signedOut()
    }
    throw toApiError(error)
  }
}

export async function streamEvents(
  path: string,
  body: any,
  onEvent: (event: any) => void,
  retried = false,
): Promise<void> {
  let response: Response
  try {
    response = await fetch(path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'text/event-stream' },
      body: JSON.stringify(body),
    })
  } catch {
    throw new ApiError(0, friendly(0, null, null))
  }
  if (response.status === 401 && !retried) {
    if (await refreshSession()) return streamEvents(path, body, onEvent, true)
    await signedOut()
  }
  if (!response.ok || !response.body) {
    let data: any = null
    try {
      data = await response.json()
    } catch {}
    const retryAfter = retryAfterOf(response.headers)
    throw new ApiError(response.status, friendly(response.status, data, retryAfter), retryAfter)
  }
  if (!(response.headers.get('content-type') || '').startsWith('text/event-stream')) {
    onEvent({ type: 'done', game: await response.json() })
    return
  }
  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  while (true) {
    const { value, done } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true }).replace(/\r\n/g, '\n')
    let cut = buffer.indexOf('\n\n')
    while (cut !== -1) {
      const block = buffer.slice(0, cut)
      buffer = buffer.slice(cut + 2)
      for (const line of block.split('\n')) {
        if (line.startsWith('data: ')) onEvent(JSON.parse(line.slice(6)))
      }
      cut = buffer.indexOf('\n\n')
    }
  }
}
