type Player = { username: string; game_id: string }

export function useAuth() {
  const player = useState<Player | null>('player', () => null)

  async function load() {
    throw new Error('TODO: GET /api/me with useRequestFetch, set player or null')
  }
  async function signIn(email: string, password: string) {
    throw new Error('TODO: POST /api/auth/login, then load()')
  }
  async function register(form: Record<string, string>) {
    throw new Error('TODO: POST /api/auth/register')
  }
  async function signOut() {
    throw new Error('TODO: POST /api/auth/logout, clear player, go to /login')
  }

  return { player, load, signIn, register, signOut }
}
