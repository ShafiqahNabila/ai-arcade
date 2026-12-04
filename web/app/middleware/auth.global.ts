const PUBLIC_PAGES = ['/login', '/forgot', '/reset']

export default defineNuxtRouteMiddleware(async (to) => {
  if (PUBLIC_PAGES.includes(to.path)) return
  const { player, load } = useAuth()
  if (!player.value) await load()
  if (!player.value) return navigateTo('/login')
})
