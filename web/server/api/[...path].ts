const ALLOWED = [
  /^health$/,
  /^auth\/(register|login|logout|logout-everywhere|refresh|forgot|reset)$/,
  /^me(\/(password|username|delete))?$/,
  /^games\/(mystery|kitchen|quiz)\/[A-Za-z0-9_\-\/]+$/,
  /^leaderboard\/(mystery|kitchen|quiz)$/,
]
const LOOPBACK = new Set(['127.0.0.1', '::1', '::ffff:127.0.0.1'])

export default defineEventHandler(async (event) => {
  const path = getRouterParam(event, 'path') || ''
  if (!ALLOWED.some((rule) => rule.test(path)) || path.includes('..')) {
    throw createError({ statusCode: 404, statusMessage: 'Not found' })
  }
  const { gatewayUrl } = useRuntimeConfig(event)
  const peer = getRequestIP(event) || ''
  const behindOwnProxy = LOOPBACK.has(peer) && !!getRequestHeader(event, 'x-forwarded-for')
  const clientIp = behindOwnProxy ? (getRequestIP(event, { xForwardedFor: true }) || peer) : peer

  return proxyRequest(event, `${gatewayUrl}/api/${path}`, {
    headers: { 'x-forwarded-for': clientIp },
  })
})
