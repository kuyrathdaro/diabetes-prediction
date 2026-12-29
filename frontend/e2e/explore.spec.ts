import type { Page } from '@playwright/test'
import { estimateExample, expect, goTo, open, percent, test } from './test'

const calculator = (page: Page) => page.getByRole('dialog', { name: 'Calculate your BMI' })
const whatIf = (page: Page) => page.getByRole('region', { name: 'What if this were different?' })
const triedPercent = (page: Page) => page.getByTestId('what-if-percent')

test('BMI calculator fills in the form, in metric and US units', async ({ page }) => {
  await open(page)
  const bmi = page.locator('input[name=bmi]')
  await page.getByRole('button', { name: 'Estimate risk' }).click()
  await expect(page.getByText('Enter a number')).toHaveCount(2)

  await page.getByRole('button', { name: 'Calculate BMI' }).click()
  await calculator(page).getByLabel('Height').fill('175')
  await calculator(page).getByLabel('Weight').fill('70')
  await expect(calculator(page).getByRole('status')).toHaveText('Your BMI is 22.9')
  await calculator(page).getByRole('button', { name: 'Use this BMI' }).click()
  await expect(calculator(page)).toHaveCount(0)
  await expect(bmi).toHaveValue('22.9')
  // The error of the BMI field is gone, the one of the family history score stays.
  await expect(page.getByText('Enter a number')).toHaveCount(1)

  await page.getByText('Without a blood test').click()
  await page.getByRole('button', { name: 'Calculate BMI' }).click()
  await calculator(page).getByText('ft, in, lb').click()
  await calculator(page).getByLabel('Height, feet').fill('5')
  await calculator(page).getByLabel('Height, inches').fill('9')
  await calculator(page).getByLabel('Weight').fill('200')
  await expect(calculator(page).getByRole('status')).toHaveText('Your BMI is 29.5')
  await page.keyboard.press('Enter')
  await expect(bmi).toHaveValue('29.5')
})

test('BMI calculator refuses missing and impossible values', async ({ page }) => {
  await open(page)
  await page.getByRole('button', { name: 'Calculate BMI' }).click()
  const use = calculator(page).getByRole('button', { name: 'Use this BMI' })
  await use.click()
  await expect(calculator(page).getByText('Enter a number')).toHaveCount(2)
  await calculator(page).getByLabel('Height').fill('1.75')
  await calculator(page).getByLabel('Weight').fill('350')
  await use.click()
  await expect(calculator(page).getByText('Enter a value from 120 to 230')).toBeVisible()
  await calculator(page).getByLabel('Height').fill('120')
  await expect(calculator(page).getByText('Check your height and weight.')).toBeVisible()
  await use.click()
  await expect(calculator(page)).toBeVisible()
})

test('"what if" sliders compare with the estimate, without saving anything', async ({ page }) => {
  const sent: string[] = []
  page.on('request', request => request.method() === 'POST' && sent.push(new URL(request.url()).search))
  await open(page)
  await expect(whatIf(page)).toHaveCount(0)
  await estimateExample(page)
  const own = await percent(page).innerText()

  await expect(whatIf(page).getByRole('slider')).toHaveCount(2)
  const glucose = whatIf(page).getByRole('slider', { name: 'Glucose' })
  await glucose.press('Home')
  await expect(whatIf(page).getByText('70 mg/dL')).toBeVisible()
  await expect(whatIf(page).getByRole('status')).toContainText('lower than yours')
  expect(parseInt(await triedPercent(page).innerText())).toBeLessThan(parseInt(own))
  await glucose.press('End')
  await expect(whatIf(page).getByRole('status')).toContainText('higher than yours')

  await whatIf(page).getByRole('button', { name: 'Back to mine' }).click()
  await expect(triedPercent(page)).toHaveCount(0)
  await expect(whatIf(page).getByText('148 mg/dL')).toBeVisible()
  // The estimate and the form stay as they were.
  await expect(percent(page)).toHaveText(own)
  await expect(page.locator('input[name=glucose]')).toHaveValue('148')
  expect(sent).toEqual(['', '?what_if=true', '?what_if=true'])

  await goTo(page, 'History')
  await expect(page.getByRole('main').getByRole('listitem')).toHaveCount(1)
})

test('"what if" follows the latest estimate, and says when the server is down', async ({ page }) => {
  await open(page)
  await page.getByText('Without a blood test').click()
  await estimateExample(page)
  const slider = whatIf(page).getByRole('slider')
  await expect(slider).toHaveCount(1)
  await slider.press('Home')
  await expect(whatIf(page).getByRole('status')).toContainText('lower than yours')

  // A BMI outside the usual range still fits on the slider.
  await page.locator('input[name=bmi]').fill('55')
  await page.getByRole('button', { name: 'Estimate risk' }).click()
  await expect(whatIf(page).getByText('55 kg/m²')).toBeVisible()
  await expect(triedPercent(page)).toHaveCount(0)

  await page.route('**/predict-diabetes/**', route => route.abort())
  await slider.press('Home')
  await expect(whatIf(page).getByText('can\'t be reached')).toBeVisible()
})
