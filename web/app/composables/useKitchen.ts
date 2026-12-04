export function useKitchen() {
  const base = '/api/games/kitchen/orders'

  function newOrder() {
    return api(base, { body: {} })
  }

  function cook(id: string, ingredients: string[], allergies: string[], servings: number) {
    return api(`${base}/${id}/cook`, { body: { ingredients, allergies, servings } })
  }

  function load(id: string) {
    return api(`${base}/${id}`)
  }

  return { newOrder, cook, load }
}
