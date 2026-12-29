import * as z from 'zod'
import type { FieldName } from '~/types/diabetes'

export interface HealthField {
  name: FieldName
  label: string
  unit?: string
  /** Shown under the input. */
  hint: string
  min: number
  max: number
  decimals?: boolean
  optional?: boolean
}

export interface FieldGroup {
  title: string
  icon: string
  fields: HealthField[]
}

/** Single source for the form, validation, result and history. */
export const fieldGroups: FieldGroup[] = [
  {
    title: 'About you',
    icon: 'i-lucide-user',
    fields: [
      { name: 'age', label: 'Age', unit: 'years', hint: 'The data covers ages 21 to 81', min: 18, max: 120 },
      { name: 'pregnancies', label: 'Pregnancies', hint: 'Number of times pregnant', min: 0, max: 20 },
      { name: 'diabetes_pedigree', label: 'Family history score', hint: 'Diabetes pedigree function. Typical: 0.24 to 0.63', min: 0.05, max: 2.5, decimals: true },
    ],
  },
  {
    title: 'Measurements',
    icon: 'i-lucide-ruler',
    fields: [
      { name: 'bmi', label: 'BMI', unit: 'kg/m²', hint: 'Healthy range: 18.5 to 24.9', min: 10, max: 80, decimals: true },
      { name: 'blood_pressure', label: 'Diastolic blood pressure', unit: 'mm Hg', hint: 'The lower number. Normal: below 80', min: 20, max: 200 },
      { name: 'skin_thickness', label: 'Skin fold thickness', unit: 'mm', hint: 'Back of the upper arm', min: 1, max: 100, optional: true },
    ],
  },
  {
    title: 'Lab results',
    icon: 'i-lucide-flask-conical',
    fields: [
      { name: 'glucose', label: 'Glucose', unit: 'mg/dL', hint: '2 hours into a glucose tolerance test. Normal: below 140', min: 40, max: 300 },
      { name: 'insulin', label: 'Insulin', unit: 'μU/mL', hint: '2 hours into the same test', min: 1, max: 900, optional: true },
    ],
  },
]

export const healthFields = fieldGroups.flatMap(group => group.fields)

export const fieldByName = Object.fromEntries(
  healthFields.map(field => [field.name, field]),
) as Record<FieldName, HealthField>

/** A real row of the dataset. Its insulin was not measured. */
export const exampleValues = {
  pregnancies: 6,
  glucose: 148,
  blood_pressure: 72,
  skin_thickness: 35,
  bmi: 33.6,
  diabetes_pedigree: 0.627,
  age: 50,
}

function fieldSchema(field: HealthField) {
  const range = `Enter a value from ${field.min} to ${field.max}`
  let number = z.number({ error: `Enter ${field.decimals ? 'a number' : 'a whole number'}` })
    .min(field.min, range)
    .max(field.max, range)
  if (!field.decimals) number = number.int('Enter a whole number')
  // A cleared input holds an empty string.
  return z.preprocess(
    value => (value === '' || value === null ? undefined : value),
    field.optional ? number.optional() : number,
  )
}

export const healthSchema = z.object(
  Object.fromEntries(healthFields.map(field => [field.name, fieldSchema(field)])) as Record<FieldName, ReturnType<typeof fieldSchema>>,
)

export function formatPercent(probability: number) {
  const percent = Math.round(probability * 100)
  if (percent < 1) return '<1%'
  if (percent > 99) return '>99%'
  return `${percent}%`
}
