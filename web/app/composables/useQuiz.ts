export function useQuiz() {
  const base = '/api/games/quiz/games'

  function newGame(topic: string) {
    return api(base, { body: { topic } })
  }

  function load(id: string) {
    return api(`${base}/${id}`)
  }

  function answer(id: string, choice: number) {
    return api(`${base}/${id}/answer`, { body: { choice } })
  }

  function next(id: string) {
    return api(`${base}/${id}/next`, { body: {} })
  }

  return { newGame, load, answer, next }
}
