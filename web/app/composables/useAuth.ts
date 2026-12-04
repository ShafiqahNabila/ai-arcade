export type Player = { username: string; game_id: string; email?: string; role?: string }

export function useAuth() {
  const player = useState<Player | null>('player', () => null)
  const checked = useState<boolean>('player-checked', () => false)

  async function load(): Promise<Player | null> {
    try {
      player.value = await $fetch<Player>('/api/me')
    } catch (error: any) {
      player.value = null
      if (error?.response?.status === 401 && (await refreshSession())) {
        try {
          player.value = await $fetch<Player>('/api/me')
        } catch {
          player.value = null
        }
      }
    }
    checked.value = true
    return player.value
  }

  async function signIn(email: string, password: string) {
    await api('/api/auth/login', { body: { email, password } })
    await load()
    await navigateTo('/')
  }

  async function register(form: { email: string; username: string; password: string; password_again: string }) {
    await api('/api/auth/register', { body: form })
    await load()
    await navigateTo('/')
  }

  async function signOut() {
    try {
      await api('/api/auth/logout', { body: {} })
    } finally {
      player.value = null
      await navigateTo('/login')
    }
  }

  async function signOutEverywhere() {
    await api('/api/auth/logout-everywhere', { body: {} })
    player.value = null
    await navigateTo('/login')
  }

  async function forgot(email: string): Promise<string> {
    const reply = await api<{ message: string }>('/api/auth/forgot', { body: { email } })
    return reply.message
  }

  async function reset(token: string, password: string, again: string): Promise<string> {
    const reply = await api<{ message: string }>('/api/auth/reset', {
      body: { token, password, password_again: again },
    })
    return reply.message
  }

  async function health(): Promise<any> {
    try {
      return await $fetch('/api/health')
    } catch {
      return null
    }
  }

  return { player, checked, load, signIn, register, signOut, signOutEverywhere, forgot, reset, health }
}
