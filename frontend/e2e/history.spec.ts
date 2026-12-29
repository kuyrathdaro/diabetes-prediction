import type { Page } from '@playwright/test'
import { estimateExample, expect, goTo, open, test } from './test'

const entries = (page: Page) => page.getByRole('main').getByRole('listitem')

/** Saves an entry the way release 1.1.0 did, with its own database version. */
const saveOldEntry = (page: Page) => page.evaluate(() => new Promise<void>((resolve, reject) => {
  const request = indexedDB.open('diabetes-db', 1750000000000)
  request.onerror = () => reject(request.error)
  request.onupgradeneeded = () => request.result.createObjectStore('history', { keyPath: 'id', autoIncrement: true })
  request.onsuccess = () => {
    const change = request.result.transaction('history', 'readwrite')
    change.objectStore('history').add({
      pregnancies: 2, glucose: 160, blood_pressure: 70, skin_thickness: 20, insulin: 85, bmi: 33,
      diabetes_pedigree: 1, age: 50, prediction: true, date: '2025-06-20T10:00:00.000Z',
    })
    change.oncomplete = () => {
      request.result.close()
      resolve()
    }
  }
}))

test('keeps earlier entries, also from the first release', async ({ page }) => {
  await open(page, '/privacy')
  await saveOldEntry(page)
  await open(page)
  await estimateExample(page)
  // A new estimate after a reload once erased everything before it.
  await open(page)
  await estimateExample(page)
  await goTo(page, 'History')
  await expect(entries(page)).toHaveCount(3)
  await expect(page.getByText('Jun 20, 2025')).toBeVisible()
})

test('deletes one entry, or all after asking', async ({ page }) => {
  await open(page)
  for (let count = 0; count < 3; count++) await estimateExample(page)
  await goTo(page, 'History')
  await expect(entries(page)).toHaveCount(3)

  await page.getByRole('button', { name: /^Delete the estimate/ }).first().click()
  await expect(entries(page)).toHaveCount(2)

  await page.getByRole('button', { name: 'Clear all' }).click()
  const dialog = page.getByRole('dialog')
  await dialog.getByRole('button', { name: 'Cancel' }).click()
  await expect(entries(page)).toHaveCount(2)
  await page.getByRole('button', { name: 'Clear all' }).click()
  await dialog.getByRole('button', { name: 'Clear all' }).click()
  await expect(page.getByText('No estimates yet.')).toBeVisible()
  await open(page, '/history')
  await expect(page.getByText('No estimates yet.')).toBeVisible()
})
