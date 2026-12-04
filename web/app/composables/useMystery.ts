export function useMystery() {
  async function newGame() { throw new Error('TODO: POST /api/games/mystery/games') }
  async function load(id: string) { throw new Error('TODO: GET /api/games/mystery/games/{id}') }
  async function ask(id: string, suspect: string, question: string) { throw new Error('TODO: stream POST .../ask') }
  async function search(id: string, room: string) { throw new Error('TODO') }
  async function files(id: string, question: string) { throw new Error('TODO') }
  async function accuse(id: string, suspect: string, weapon: string) { throw new Error('TODO') }
  async function confirm(id: string, yes: boolean) { throw new Error('TODO') }
  return { newGame, load, ask, search, files, accuse, confirm }
}
