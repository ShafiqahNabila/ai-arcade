const VERY_COMMON = ['password123', '1234567890', 'qwertyuiop', 'iloveyou123', 'letmein12345', 'football123']

export type Check = { label: string; ok: boolean }

export function passwordChecks(password: string, email = '', username = '', again: string | null = null): Check[] {
  const lowered = password.toLowerCase()
  const checks: Check[] = [
    { label: 'At least 10 characters', ok: password.length >= 10 },
    { label: 'At most 256 characters', ok: password.length > 0 && password.length <= 256 },
    {
      label: 'Not your email or username',
      ok: password.length > 0 && lowered !== email.trim().toLowerCase() && lowered !== username.trim().toLowerCase(),
    },
    { label: 'Not a very common password', ok: password.length > 0 && !VERY_COMMON.includes(lowered) },
  ]
  if (again !== null) checks.push({ label: 'Both passwords match', ok: password.length > 0 && password === again })
  return checks
}

export function usernameOk(username: string): boolean {
  return /^[A-Za-z0-9_]{3,20}$/.test(username.trim())
}
