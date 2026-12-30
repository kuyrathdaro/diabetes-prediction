import { test as base, expect } from '@playwright/test'
import type { Page } from '@playwright/test'

export { expect }

export const API = process.env.E2E_API ?? 'http://localhost:8000'

/** Every test also fails on page errors, requests to other sites, and pages wider than the screen. */
export const test = base.extend<{ checks: void }, { demoOnly: void }>({
  demoOnly: [async ({ playwright }, use) => {
    const request = await playwright.request.newContext()
    const { data } = await (await request.get(`${API}/models`)).json()
    await request.dispose()
    // The tests train models and switch versions, which must never happen to real ones.
    if (!data.demo) throw new Error('Start the app with DEMO=1 to run these tests.')
    await use()
  }, { scope: 'worker', auto: true }],

  checks: [async ({ page }, use) => {
    const errors: string[] = []
    const otherSites = new Set<string>()
    page.on('pageerror', error => errors.push(error.message))
    page.on('request', (request) => {
      const { protocol, hostname } = new URL(request.url())
      if (protocol.startsWith('http') && hostname !== 'localhost') otherSites.add(hostname)
    })
    await use()
    expect(errors).toEqual([])
    expect([...otherSites]).toEqual([])
    expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(0)
  }, { auto: true }],
})

/** Opens a page and waits until it reacts to clicks. */
export async function open(page: Page, path = '/') {
  await page.goto(path)
  await page.waitForFunction(() => {
    const nuxt = (window as unknown as { useNuxtApp?: () => { isHydrating?: boolean } }).useNuxtApp?.()
    return nuxt && !nuxt.isHydrating
  })
}

export const percent = (page: Page) => page.getByTestId('percent')
export const consent = (page: Page) => page.getByRole('checkbox', { name: 'I agree that my health answers are sent' })

/** Gives consent where the form asks for it, then asks for the estimate. */
export async function estimate(page: Page) {
  if (await consent(page).count() && !await consent(page).isChecked()) await consent(page).click()
  await page.getByRole('button', { name: 'Estimate risk' }).click()
}

export const tryExample = (page: Page) => page.getByRole('button', { name: 'Try an example' }).click()

/** Examples come at random. Tries until it gets the one the tests know, by its age: lab, survey or 10 years. */
export async function fillSample(page: Page) {
  await expect(async () => {
    await tryExample(page)
    await expect(page.locator('input[name=age]')).toHaveValue(/^(50|62|52)$/, { timeout: 200 })
  }).toPass({ intervals: [0], timeout: 20_000 })
}

export async function estimateExample(page: Page) {
  await fillSample(page)
  await estimate(page)
  await expect(percent(page)).toHaveText(/^[<>]?\d+%$/)
}

/** Follows a link in the header, without reloading the page. */
export const goTo = (page: Page, name: 'Predict' | 'History') =>
  page.getByRole('navigation', { name: 'Main' }).getByRole('link', { name }).click()
