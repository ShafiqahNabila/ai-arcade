const ALLOWED = [
  /^health$/,
  /^auth\/(register|login|logout|logout-everywhere|refresh|forgot|reset)$/,
  /^me(\/(password|username|delete))?$/,
  /^games\/(mystery|kitchen|quiz)\/[A-Za-z0-9_\-\/]+$/,
  /^leaderboard\/(mystery|kitchen|quiz)$/,
]

export default defineEventHandler(async (event) => {
  const path = getRouterParam(event, 'path') || ''
  if (!ALLOWED.some((rule) => rule.test(path))) {
    throw createError({ statusCode: 404, statusMessage: 'Not found' })
  }
  throw createError({ statusCode: 501, statusMessage: 'TODO: forward to the gateway with proxyRequest' })
})
