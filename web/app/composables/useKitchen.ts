export function useKitchen() {
  async function newOrder() { throw new Error('TODO: POST /api/games/kitchen/orders') }
  async function cook(id: string, ingredients: string[], allergies: string[]) { throw new Error('TODO: POST .../cook') }
  async function poll(id: string) { throw new Error('TODO: GET .../orders/{id} every 1-2 s until done or failed') }
  return { newOrder, cook, poll }
}
