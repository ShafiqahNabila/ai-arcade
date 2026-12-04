export type GameName = 'mystery' | 'kitchen' | 'quiz'

export const GAMES: { slug: GameName; name: string; rules: string }[] = [
  { slug: 'mystery', name: 'Midnight Mansion', rules: 'Question five suspects, search four rooms, read the files, then accuse once.' },
  { slug: 'kitchen', name: 'Fridge Wars', rules: 'Type your leftovers and allergies; a chef, a nutritionist and a critic do the rest.' },
  { slug: 'quiz', name: 'Quiz Showdown', rules: 'Five rounds against three AI contestants. 30 seconds a question, 10 points a hit.' },
]

export function useLeaderboard(game: GameName) {
  function load() {
    return api(`/api/leaderboard/${game}`)
  }
  return { load }
}

export function remembered(key: string): string | null {
  try {
    return localStorage.getItem(key)
  } catch {
    return null
  }
}

export function remember(key: string, value: string | null) {
  try {
    if (value) localStorage.setItem(key, value)
    else localStorage.removeItem(key)
  } catch {}
}
