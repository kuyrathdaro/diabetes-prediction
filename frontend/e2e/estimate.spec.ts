import { consent, estimate, estimateExample, expect, fillSample, goTo, open, percent, test, tryExample } from './test'

test('lab form rejects missing and impossible values', async ({ page }) => {
  await open(page)
  await estimate(page)
  await expect(page.getByText(/^Enter a (whole )?number$/)).toHaveCount(6)

  const glucose = page.locator('input[name=glucose]')
  await glucose.fill('85.5')
  await estimate(page)
  await expect(page.getByText('Enter a whole number')).not.toHaveCount(0)
  await glucose.fill('999')
  await estimate(page)
  await expect(page.getByText('Enter a value from 40 to 300')).toBeVisible()
  await expect(percent(page)).toHaveCount(0)
})

test('lab example gives an estimate with its reasons', async ({ page }) => {
  await open(page)
  await estimateExample(page)
  await expect(percent(page)).toBeInViewport()
  await expect(page.getByText('35% cut-off')).toBeVisible()
  await expect(page.getByText('Estimated without insulin.')).toBeVisible()
  await expect(page.getByRole('region', { name: 'What moved this estimate' }).getByRole('listitem')).toHaveCount(7)
  await expect(page.getByText('Don\'t rely on this estimate')).toBeVisible()
  await expect(page.getByText('This is not a diagnosis')).toBeVisible()
})

test('"Try an example" picks one of four at random, for lower and higher risks', async ({ page }) => {
  test.slow()
  await open(page)
  const age = page.locator('input[name=age]')
  for (const option of ['With lab results', 'Without a blood test', 'In the next 10 years']) {
    await page.getByText(option, { exact: true }).click()
    const seen = new Map<string, number>()
    let last = ''
    // At random, all four usually turn up within ten taps.
    for (let tap = 0; tap < 60 && seen.size < 4; tap++) {
      await tryExample(page)
      await expect(age).not.toHaveValue(last)
      last = await age.inputValue()
      if (seen.has(last)) continue
      // The result of the last example is gone.
      await expect(percent(page)).toHaveCount(0)
      await estimate(page)
      await expect(percent(page)).toHaveText(/^[<>]?\d+%$/)
      seen.set(last, parseInt((await percent(page).innerText()).replace(/\D/g, '')))
    }
    expect(seen.size, option).toBe(4)
    expect(Math.min(...seen.values()), option).toBeLessThan(12)
    expect(Math.max(...seen.values()), option).toBeGreaterThan(30)
  }
})

test('higher glucose gives a higher estimate', async ({ page }) => {
  await open(page)
  await fillSample(page)
  const glucose = page.locator('input[name=glucose]')
  await glucose.fill('80')
  await estimate(page)
  await expect(page.getByText('Lower estimated risk')).toBeVisible()
  await glucose.fill('195')
  await estimate(page)
  await expect(page.getByText('Higher estimated risk')).toBeVisible()
})

test('each option says who it suits', async ({ page }) => {
  await open(page)
  const guide = page.getByRole('region', { name: /^Who .* is for$/ })
  await expect(guide).toContainText('Women from 21')
  await expect(guide).toContainText('see a doctor')
  await page.getByText('Without a blood test').click()
  await expect(guide).toContainText('Men and women from 20')
  await page.getByText('In the next 10 years').click()
  await expect(guide).toContainText('from 35 to 64 without diabetes')
})

test('every result leads to when to see a doctor', async ({ page }) => {
  for (const option of ['With lab results', 'Without a blood test', 'In the next 10 years']) {
    await open(page)
    await page.getByText(option, { exact: true }).click()
    await estimateExample(page)
    const advice = page.getByRole('main').getByText('This is not a diagnosis')
    await expect(advice).toContainText('blood test')
    await advice.getByRole('link', { name: 'When to see a doctor' }).click()
    await expect(page.getByRole('heading', { name: 'When to see a doctor' })).toBeVisible()
    await expect(page.getByText('Get emergency help right away')).toBeVisible()
  }
})

test('the form names the terms, and where the answers go', async ({ page }) => {
  await open(page)
  const main = page.getByRole('main')
  await expect(main.getByText('They aren\'t saved there')).toBeVisible()
  await page.getByText('In the next 10 years').click()
  await expect(main.getByText('stay in this browser')).toBeVisible()
  await main.getByRole('link', { name: 'Terms' }).click()
  await expect(page.getByText('without any warranty')).toBeVisible()
  await expect(page.getByText('As far as the law allows')).toBeVisible()
})

test('nothing is sent without consent', async ({ page }) => {
  const sent: string[] = []
  page.on('request', request => request.method() === 'POST' && sent.push(request.url()))
  const send = page.getByRole('button', { name: 'Estimate risk' })
  await open(page)
  for (const option of ['With lab results', 'Without a blood test']) {
    await page.getByText(option, { exact: true }).click()
    await fillSample(page)
    await expect(consent(page)).not.toBeChecked()
    await send.click()
    await expect(page.getByText('Tick this box to get an estimate')).toBeVisible()
  }
  expect(sent).toEqual([])

  await consent(page).click()
  await expect(page.getByText('Tick this box to get an estimate')).toHaveCount(0)
  await send.click()
  await expect(percent(page)).toBeVisible()
  await expect(page.getByText('What if this were different?')).toBeVisible()
  expect(sent).toHaveLength(1)

  // Withdrawn: the sliders would send values too, so they go away.
  await consent(page).click()
  await expect(page.getByText('What if this were different?')).toHaveCount(0)
  await send.click()
  await expect(page.getByText('Tick this box to get an estimate')).toBeVisible()
  expect(sent).toHaveLength(1)

  // The 10-year test sends nothing, so it doesn't ask. The next visit asks again.
  await page.getByText('In the next 10 years').click()
  await expect(consent(page)).toHaveCount(0)
  await open(page)
  await expect(consent(page)).not.toBeChecked()
})

test('survey can be answered by hand', async ({ page }) => {
  await open(page)
  await page.getByText('Without a blood test').click()
  await estimate(page)
  await expect(page.getByText(/^(Enter a (whole )?number|Choose an answer)$/)).toHaveCount(10)

  await page.locator('input[name=age]').fill('30')
  await page.locator('input[name=bmi]').fill('22.5')
  await page.getByRole('combobox').click()
  await page.getByRole('option', { name: 'Very good' }).click()
  const answers = {
    'Sex': 'Male',
    'Physically active': 'Yes',
    'Difficulty walking': 'No',
    'High blood pressure': 'No',
    'High cholesterol': 'No',
    'Heart disease': 'No',
    'Diabetes in the family': 'No',
  }
  for (const [question, answer] of Object.entries(answers)) {
    // The label covers the radio button, so click what a person would.
    await page.getByRole('radiogroup', { name: question }).getByText(answer, { exact: true }).click()
  }
  await estimate(page)
  await expect(page.getByText('Below-average estimated risk')).toBeVisible()
})

test('a young person is compared with others of the same age', async ({ page }) => {
  await open(page)
  await page.getByText('Without a blood test').click()
  await fillSample(page)
  await page.locator('input[name=age]').fill('22')
  await page.locator('input[name=bmi]').fill('40')
  await page.getByRole('radiogroup', { name: 'Physically active' }).getByText('Yes', { exact: true }).click()
  await page.getByRole('combobox').click()
  await page.getByRole('option', { name: 'Fair' }).click()
  await page.getByRole('radiogroup', { name: 'High cholesterol' }).getByText('No', { exact: true }).click()
  await page.getByRole('radiogroup', { name: 'Diabetes in the family' }).getByText('Yes', { exact: true }).click()
  await estimate(page)
  await expect(page.getByText('High for your age')).toBeVisible()
  await expect(page.getByText('times the average for your age')).toBeVisible()
  await expect(page.getByText('well above most people your age')).toBeVisible()
  await goTo(page, 'History')
  await expect(page.getByText(/^High for your age: \d+%$/)).toBeVisible()
})

test('a version from the phone survey keeps its own questions', async ({ page }) => {
  // The answer of a server whose live version was trained before NHANES.
  await page.route('**/models', async (route) => {
    const response = await route.fetch()
    const body = await response.json()
    await route.fulfill({ response, json: { ...body, data: { ...body.data, datasets: { ...body.data.datasets, survey: null } } } })
  })
  await open(page)
  await expect(page.getByText('CDC phone survey')).toBeVisible()
  await page.getByText('Without a blood test').click()
  await expect(page.getByText('Men and women from 18')).toBeVisible()
  await expect(page.getByText('The data covers ages 18 and over')).toBeVisible()
  await expect(page.getByText('High cholesterol')).toBeVisible()
  await expect(page.getByText('Diabetes in the family')).toHaveCount(0)
  await fillSample(page)
  const request = page.waitForRequest('**/predict-diabetes/survey')
  await estimate(page)
  expect((await request).postDataJSON()).not.toHaveProperty('family_history')
})

test('each way of estimating keeps its own answers and result', async ({ page }) => {
  await open(page)
  await estimateExample(page)
  const lab = await percent(page).innerText()

  await page.getByText('Without a blood test').click()
  await expect(percent(page)).toHaveCount(0)
  await estimateExample(page)
  await expect(page.getByText('survey average')).toBeVisible()

  await page.getByText('With lab results').click()
  await expect(percent(page)).toHaveText(lab)
  await goTo(page, 'History')
  await expect(page.getByRole('heading', { name: 'History' })).toBeVisible()
  await goTo(page, 'Predict')
  await expect(percent(page)).toHaveText(lab)
  await expect(page.locator('input[name=glucose]')).toHaveValue('148')
})

test('demo mode is marked everywhere', async ({ page }) => {
  await open(page)
  await expect(page.getByText('Demo mode')).toBeVisible()
  await estimateExample(page)
  await expect(page.getByText('says nothing about you')).toBeVisible()
  await goTo(page, 'History')
  await expect(page.getByText('Demo, made-up data')).toBeVisible()
})

test('says so when the server is down', async ({ page }) => {
  await open(page)
  await page.route('**/predict-diabetes', route => route.abort())
  await fillSample(page)
  await estimate(page)
  await expect(page.getByText('can\'t be reached')).toBeVisible()
})

test('unknown addresses get a helpful page', async ({ page }) => {
  await page.goto('/nope')
  await expect(page.getByText('Page not found')).toBeVisible()
})
