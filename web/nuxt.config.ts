export default defineNuxtConfig({
  compatibilityDate: '2026-12-01',
  devtools: { enabled: false },
  ssr: true,
  runtimeConfig: {
    gatewayUrl: process.env.GATEWAY_URL || 'http://127.0.0.1:8300',
  },
  routeRules: {
    '/**': {
      headers: {
        'X-Content-Type-Options': 'nosniff',
        'Referrer-Policy': 'no-referrer',
        'X-Frame-Options': 'DENY',
      },
    },
    '/api/**': { headers: { 'Cache-Control': 'no-store' } },
  },
})
