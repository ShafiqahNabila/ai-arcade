export function useMystery() {
  const base = '/api/games/mystery/games'

  function newGame() {
    return api(base, { body: {} })
  }

  function load(id: string) {
    return api(`${base}/${id}`)
  }

  async function ask(id: string, suspect: string, question: string, onWord: (text: string) => void) {
    let result: any = null
    let failure = ''
    await streamEvents(`${base}/${id}/ask`, { suspect, question }, (event) => {
      if (event.type === 'word') onWord(event.text)
      else if (event.type === 'done') result = event.game
      else if (event.type === 'error') failure = event.message
    })
    if (failure) throw new ApiError(503, failure)
    return result
  }

  function search(id: string, room: string) {
    return api(`${base}/${id}/search`, { body: { room } })
  }

  function files(id: string, question: string) {
    return api(`${base}/${id}/files`, { body: { question } })
  }

  function accuse(id: string, suspect: string, weapon: string) {
    return api(`${base}/${id}/accuse`, { body: { suspect, weapon } })
  }

  function confirm(id: string, yes: boolean) {
    return api(`${base}/${id}/confirm`, { body: { yes } })
  }

  return { newGame, load, ask, search, files, accuse, confirm }
}
