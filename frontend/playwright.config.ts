import { defineConfig, devices } from '@playwright/test'

// Runs against an app that is already started in demo mode. See "Browser tests" in README.md.
export default defineConfig({
  testDir: './e2e',
  // The admin tests change what visitors see, so tests take turns.
  workers: 1,
  forbidOnly: !!process.env.CI,
  reporter: process.env.CI ? [['github'], ['list'], ['html', { open: 'never' }]] : 'list',
  use: {
    baseURL: process.env.E2E_URL ?? 'http://localhost:3000',
    screenshot: 'only-on-failure',
    trace: 'retain-on-failure',
    // Only needed where Playwright can't download its own browser.
    launchOptions: { executablePath: process.env.E2E_CHROMIUM },
  },
  projects: [
    { name: 'desktop', use: devices['Desktop Chrome'] },
    { name: 'phone', use: devices['Pixel 7'], testIgnore: 'admin.spec.ts' },
  ],
})
