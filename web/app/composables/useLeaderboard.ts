export function useLeaderboard(game: 'mystery' | 'kitchen' | 'quiz') {
  async function load() { throw new Error(`TODO: GET /api/leaderboard/${game}`) }
  return { load }
}
