// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2026-12-01',
  devtools: { enabled: true },
  modules: ['@nuxt/ui', '@pinia/nuxt'],
  css: ['~/assets/css/main.css'],
  // Icons ship with the app, so visitors never contact an icon service.
  icon: {
    fallbackToApi: false,
    serverBundle: 'local',
    clientBundle: { scan: true },
  },
  app: {
    head: {
      htmlAttrs: { lang: 'en' },
      link: [{ rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg' }],
    },
  },
  // The admin page needs the browser's saved session, so it skips server rendering.
  routeRules: {
    '/admin': { ssr: false },
  },
  runtimeConfig: {
    public: {
      // Override with NUXT_PUBLIC_API_BASE.
      apiBase: 'http://localhost:8000',
      // Shown on the privacy page, for example an email address. Override with NUXT_PUBLIC_CONTACT.
      contact: '',
    },
  },
})
