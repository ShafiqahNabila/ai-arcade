export function useQuiz() {
  async function newGame(topic: string) { throw new Error('TODO: POST /api/games/quiz/games') }
  async function load(id: string) { throw new Error('TODO: GET /api/games/quiz/games/{id}') }
  async function answer(id: string, choice: number) { throw new Error('TODO: POST .../answer') }
  async function next(id: string) { throw new Error('TODO: POST .../next') }
  return { newGame, load, answer, next }
}
