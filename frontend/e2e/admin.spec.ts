import type { Page } from '@playwright/test'
import { estimate, estimateExample, expect, open, test } from './test'

const PASSWORD = process.env.ADMIN_PASSWORD ?? ''

const lab = (page: Page) => page.getByRole('region', { name: 'With lab results' })
const survey = (page: Page) => page.getByRole('region', { name: 'Without a blood test' })

async function signIn(page: Page, password = PASSWORD) {
  await open(page, '/admin')
  await page.getByLabel('Password').fill(password)
  await page.getByRole('button', { name: 'Sign in' }).click()
}

test.beforeAll(() => {
  if (!PASSWORD) throw new Error('Set ADMIN_PASSWORD to the same password as the server.')
})

test('needs the right password, and signs out', async ({ page }) => {
  await signIn(page, 'not the password')
  await expect(page.getByText('Wrong password.')).toBeVisible()
  await signIn(page)
  await expect(page.getByRole('heading', { name: 'Models' })).toBeVisible()
  await open(page, '/admin')
  await expect(page.getByRole('heading', { name: 'Models' })).toBeVisible()
  await page.getByRole('button', { name: 'Sign out' }).click()
  await open(page, '/admin')
  await expect(page.getByLabel('Password')).toBeVisible()
})

test('trains a version, makes it live and goes back', async ({ page }) => {
  await signIn(page)
  const versions = lab(page).getByRole('listitem')
  await expect(versions).not.toHaveCount(0)
  const before = await versions.count()
  const old = await versions.filter({ hasText: 'Live' }).locator('p').first().innerText()

  await lab(page).getByRole('combobox').click()
  await page.getByRole('option', { name: 'Gradient boosting' }).click()
  await lab(page).getByRole('button', { name: 'Train new version' }).click()
  await expect(lab(page).getByText('Training finished')).toBeVisible({ timeout: 60_000 })
  await expect(versions).toHaveCount(before + 1)
  const added = versions.first()
  await expect(added).toContainText('Gradient boosting')

  await added.getByRole('button', { name: 'Make live' }).click()
  await page.getByRole('dialog').getByRole('button', { name: 'Make live' }).click()
  await expect(added.getByRole('button', { name: 'Make live' })).toHaveCount(0)
  await expect(page.getByRole('region', { name: 'Recent activity' }).getByRole('listitem').first()).toContainText('Made a version live')

  // Leaves the server as it was.
  const date = old.split('\n')[0]!.trim()
  await versions.filter({ hasText: date }).getByRole('button', { name: 'Make live' }).click()
  await page.getByRole('dialog').getByRole('button', { name: 'Make live' }).click()
  await expect(versions.filter({ hasText: date }).getByRole('button', { name: 'Make live' })).toHaveCount(0)
})

test('turns a way of estimating off for visitors', async ({ page, context }) => {
  const visitor = await context.newPage()
  await open(visitor)
  await visitor.getByRole('button', { name: 'Try an example' }).click()

  await signIn(page)
  const labSwitch = lab(page).getByRole('switch')
  await labSwitch.click()
  await expect(labSwitch).not.toBeChecked()
  try {
    // Someone who still has the form open is told.
    await estimate(visitor)
    await expect(visitor.getByText('This option is turned off right now')).toBeVisible()
    await open(visitor)
    await expect(visitor.getByText('How do you want to estimate it?')).toHaveCount(0)
    await estimateExample(visitor)
    await expect(visitor.getByText('survey average')).toBeVisible()

    await survey(page).getByRole('switch').click()
    await expect(page.getByText('At least one option must stay on.')).toBeVisible()
    await expect(survey(page).getByRole('switch')).toBeChecked()
  }
  finally {
    await labSwitch.click()
    await expect(labSwitch).toBeChecked()
  }
})
