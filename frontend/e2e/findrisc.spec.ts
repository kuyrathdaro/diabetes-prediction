import { findrisc } from '../app/utils/findrisc'
import { estimate, expect, goTo, open, percent, test } from './test'

const lowest = {
  age: 30, sex: 'female', bmi: 22, waist: 70, daily_activity: true, daily_vegetables: true,
  blood_pressure_medicine: false, high_blood_sugar: false, relatives: 'none',
}

test('the 10-year test gives the published points', () => {
  // Each answer changed on its own, on both sides of every limit.
  const published: [object, number][] = [
    [{}, 0],
    [{ age: 44 }, 0], [{ age: 45 }, 2], [{ age: 54 }, 2], [{ age: 55 }, 3], [{ age: 64 }, 3], [{ age: 65 }, 4],
    [{ bmi: 24.9 }, 0], [{ bmi: 25 }, 1], [{ bmi: 29.9 }, 1], [{ bmi: 30 }, 3],
    [{ waist: 79.9 }, 0], [{ waist: 80 }, 3], [{ waist: 88 }, 3], [{ waist: 88.1 }, 4],
    [{ sex: 'male', waist: 93.9 }, 0], [{ sex: 'male', waist: 94 }, 3], [{ sex: 'male', waist: 102 }, 3], [{ sex: 'male', waist: 102.1 }, 4],
    [{ daily_activity: false }, 2], [{ daily_vegetables: false }, 1],
    [{ blood_pressure_medicine: true }, 2], [{ high_blood_sugar: true }, 5],
    [{ relatives: 'distant' }, 3], [{ relatives: 'close' }, 5],
  ]
  for (const [change, points] of published) {
    expect(findrisc({ ...lowest, ...change }).total, JSON.stringify(change)).toBe(points)
  }
})

test('the 10-year test gives the published risk for every score', () => {
  // The answers that together reach each score.
  const parts = { relatives: 'close', high_blood_sugar: true }
  const scores: [object, number, number][] = [
    [{ relatives: 'close', daily_vegetables: false }, 6, 0.01],
    [{ relatives: 'close', daily_activity: false }, 7, 0.04],
    [{ ...parts, daily_vegetables: false }, 11, 0.04],
    [{ ...parts, daily_activity: false }, 12, 0.17],
    [{ ...parts, age: 65 }, 14, 0.17],
    [{ ...parts, age: 65, daily_vegetables: false }, 15, 0.33],
    [{ ...parts, age: 65, waist: 90, daily_activity: false }, 20, 0.33],
    [{ ...parts, age: 65, waist: 90, bmi: 31 }, 21, 0.5],
    [{ ...parts, age: 65, waist: 90, bmi: 31, daily_activity: false, daily_vegetables: false, blood_pressure_medicine: true }, 26, 0.5],
  ]
  for (const [change, total, risk] of scores) {
    const score = findrisc({ ...lowest, ...change })
    expect([score.total, score.level.risk, score.raised]).toEqual([total, risk, total >= 12])
  }
})

test('the 10-year test works in the browser only', async ({ page }) => {
  await open(page)
  await expect(page.getByText('In the next 10 years')).toBeVisible()
  const sent: string[] = []
  page.on('request', request => sent.push(request.url()))
  await page.getByText('In the next 10 years').click()
  await estimate(page)
  await expect(page.getByText(/^(Enter a (whole )?number|Choose an answer)$/)).toHaveCount(9)

  await page.getByRole('button', { name: 'Try an example' }).click()
  await estimate(page)
  await expect(percent(page)).toHaveText('17%')
  await expect(page.getByTestId('points')).toHaveText('14')
  await expect(page.getByText('Moderate risk in the next 10 years')).toBeVisible()
  await expect(page.getByRole('region', { name: 'Where your points come from' }).getByRole('listitem')).toHaveCount(8)
  await expect(page.getByText('This is not a diagnosis')).toBeVisible()
  // The answers of the last estimate stay in the result while the form changes.
  await page.locator('input[name=waist]').fill('75')
  await expect(page.getByTestId('points')).toHaveText('14')
  await estimate(page)
  await expect(page.getByTestId('points')).toHaveText('10')
  await expect(percent(page)).toHaveText('4%')
  expect(sent.filter(url => url.includes('predict-diabetes'))).toEqual([])

  await goTo(page, 'History')
  await expect(page.getByText('Slightly raised risk in the next 10 years: 4%')).toBeVisible()
  await expect(page.getByText('Moderate risk in the next 10 years: 17%')).toBeVisible()
  await expect(page.getByText('Demo, made-up data')).toHaveCount(0)
})
