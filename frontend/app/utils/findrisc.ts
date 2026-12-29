import type { HealthValues, PredictionResult } from '../types/diabetes'

/**
 * FINDRISC, the Finnish test for the risk of type 2 diabetes in the next 10 years.
 * By Jaana Lindström and Jaakko Tuomilehto: https://doi.org/10.2337/diacare.26.3.725
 * Points and risk levels as published by the Canadian Task Force on Preventive Health Care.
 * It only adds up points, so it runs in the browser and the answers never leave it.
 */
export const FINDRISC_MAX = 26

/** `from`: the lowest score of the level. `risk`: how many people with it get diabetes within 10 years. */
const levels = [
  { from: 0, label: 'Low risk', risk: 0.01, people: '1 in 100' },
  { from: 7, label: 'Slightly raised risk', risk: 0.04, people: '1 in 25' },
  { from: 12, label: 'Moderate risk', risk: 0.17, people: '1 in 6' },
  { from: 15, label: 'High risk', risk: 0.33, people: '1 in 3' },
  { from: 21, label: 'Very high risk', risk: 0.5, people: '1 in 2' },
]

/** From here up, the estimate gets a warning. */
const RAISED = 12

export type Relatives = 'none' | 'distant' | 'close'

const agePoints = (age: number) => (age < 45 ? 0 : age < 55 ? 2 : age < 65 ? 3 : 4)
const bmiPoints = (bmi: number) => (bmi < 25 ? 0 : bmi < 30 ? 1 : 3)

function waistPoints(waist: number, sex: unknown) {
  const [raised, high] = sex === 'male' ? [94, 102] : [80, 88]
  return waist < raised ? 0 : waist <= high ? 3 : 4
}

export function findrisc(values: Record<string, unknown>) {
  const relatives: Record<Relatives, number> = { none: 0, distant: 3, close: 5 }
  const points: Record<string, number> = {
    age: agePoints(values.age as number),
    bmi: bmiPoints(values.bmi as number),
    waist: waistPoints(values.waist as number, values.sex),
    daily_activity: values.daily_activity ? 0 : 2,
    daily_vegetables: values.daily_vegetables ? 0 : 1,
    blood_pressure_medicine: values.blood_pressure_medicine ? 2 : 0,
    high_blood_sugar: values.high_blood_sugar ? 5 : 0,
    relatives: relatives[values.relatives as Relatives],
  }
  const total = Object.values(points).reduce((sum, value) => sum + value, 0)
  const level = levels.findLast(({ from }) => total >= from)!
  return { points, total, level, raised: total >= RAISED }
}

/** In the shape of an answer from the server, so the store and the history treat it the same. */
export function calculateFindrisc(values: HealthValues): PredictionResult {
  const { level, raised } = findrisc(values)
  return {
    prediction: raised ? 1 : 0,
    probability: level.risk,
    cutoff: levels.find(({ from }) => from === RAISED)!.risk,
    age_average: null,
    high_for_age: false,
    factors: [],
    model_version: 'findrisc',
    demo: false,
  }
}
