import * as z from 'zod'
import type { HealthValues, ModelId } from '~/types/diabetes'

interface BaseField {
  name: string
  label: string
  /** Shown under the input. */
  hint?: string
  optional?: boolean
}

export interface NumberField extends BaseField {
  type: 'number'
  unit?: string
  min: number
  max: number
  decimals?: boolean
  /** Offers a "what if" slider over this range. Only for values where a higher one means a higher risk. */
  whatIf?: { min: number, max: number, step: number }
}

export interface ChoiceField extends BaseField {
  type: 'choice'
  options: { label: string, value: number | string | boolean }[]
}

export type HealthField = NumberField | ChoiceField

export interface FieldGroup {
  title: string
  icon: string
  fields: HealthField[]
}

export interface PredictionModel {
  id: ModelId
  endpoint: string
  name: string
  icon: string
  /** One line in the model picker. */
  summary: string
  groups: FieldGroup[]
  example: HealthValues
  higherLabel: string
  lowerLabel: string
  /** Explains the percentage. */
  meaning: (percent: string) => string
  cutoffLabel: (percent: string) => string
}

// From a healthy weight upwards: a lower estimate must never reward being underweight.
const bmiWhatIf = { min: 18.5, max: 45, step: 0.5 }

const yesNo = [{ label: 'Yes', value: true }, { label: 'No', value: false }]

/** Single source for the forms, validation, result and history. */
export const models: Record<ModelId, PredictionModel> = {
  lab: {
    id: 'lab',
    endpoint: '/predict-diabetes',
    name: 'With lab results',
    icon: 'i-lucide-flask-conical',
    summary: 'Uses a glucose test. Pima study of 768 women.',
    higherLabel: 'Higher estimated risk',
    lowerLabel: 'Lower estimated risk',
    meaning: percent => `In the study data, about ${percent} of people with a score like this had diabetes.`,
    cutoffLabel: percent => `${percent} cut-off`,
    // A real row of the dataset. Its insulin was not measured.
    example: {
      pregnancies: 6,
      glucose: 148,
      blood_pressure: 72,
      skin_thickness: 35,
      bmi: 33.6,
      diabetes_pedigree: 0.627,
      age: 50,
    },
    groups: [
      {
        title: 'About you',
        icon: 'i-lucide-user',
        fields: [
          { type: 'number', name: 'age', label: 'Age', unit: 'years', hint: 'The data covers ages 21 to 81', min: 18, max: 120 },
          { type: 'number', name: 'pregnancies', label: 'Pregnancies', hint: 'Number of times pregnant', min: 0, max: 20 },
          { type: 'number', name: 'diabetes_pedigree', label: 'Family history score', hint: 'Diabetes pedigree function. Typical: 0.24 to 0.63', min: 0.05, max: 2.5, decimals: true },
        ],
      },
      {
        title: 'Measurements',
        icon: 'i-lucide-ruler',
        fields: [
          { type: 'number', name: 'bmi', label: 'BMI', unit: 'kg/m²', hint: 'Healthy range: 18.5 to 24.9', min: 10, max: 80, decimals: true, whatIf: bmiWhatIf },
          { type: 'number', name: 'blood_pressure', label: 'Diastolic blood pressure', unit: 'mm Hg', hint: 'The lower number. Normal: below 80', min: 20, max: 200 },
          { type: 'number', name: 'skin_thickness', label: 'Skin fold thickness', unit: 'mm', hint: 'Back of the upper arm', min: 1, max: 100, optional: true },
        ],
      },
      {
        title: 'Lab results',
        icon: 'i-lucide-flask-conical',
        fields: [
          { type: 'number', name: 'glucose', label: 'Glucose', unit: 'mg/dL', hint: '2 hours into a glucose tolerance test. Normal: below 140', min: 40, max: 300, whatIf: { min: 70, max: 200, step: 1 } },
          { type: 'number', name: 'insulin', label: 'Insulin', unit: 'μU/mL', hint: '2 hours into the same test', min: 1, max: 900, optional: true },
        ],
      },
    ],
  },
  survey: {
    id: 'survey',
    endpoint: '/predict-diabetes/survey',
    name: 'Without a blood test',
    icon: 'i-lucide-clipboard-list',
    summary: 'Ten questions. CDC health survey of 30,919 US adults.',
    higherLabel: 'Above-average estimated risk',
    lowerLabel: 'Below-average estimated risk',
    meaning: percent => `In the survey, about ${percent} of people with answers like these had diabetes. Some of them didn't know it.`,
    cutoffLabel: percent => `${percent} survey average`,
    example: {
      age: 62,
      sex: 'female',
      bmi: 31.5,
      general_health: 3,
      physical_activity: true,
      high_blood_pressure: true,
      high_cholesterol: true,
      heart_disease: false,
      difficulty_walking: false,
      family_history: false,
    },
    groups: [
      {
        title: 'About you',
        icon: 'i-lucide-user',
        fields: [
          { type: 'number', name: 'age', label: 'Age', unit: 'years', hint: 'The data covers ages 20 and over', min: 18, max: 120 },
          { type: 'number', name: 'bmi', label: 'BMI', unit: 'kg/m²', hint: 'Healthy range: 18.5 to 24.9', min: 12, max: 80, decimals: true, whatIf: bmiWhatIf },
          { type: 'choice', name: 'sex', label: 'Sex', options: [{ label: 'Female', value: 'female' }, { label: 'Male', value: 'male' }] },
          { type: 'choice', name: 'family_history', label: 'Diabetes in the family', hint: 'A parent, brother or sister has it', options: yesNo },
        ],
      },
      {
        title: 'Your health',
        icon: 'i-lucide-heart-pulse',
        fields: [
          {
            type: 'choice',
            name: 'general_health',
            label: 'General health',
            hint: 'How you would rate it overall',
            options: ['Excellent', 'Very good', 'Good', 'Fair', 'Poor'].map((label, index) => ({ label, value: index + 1 })),
          },
          { type: 'choice', name: 'physical_activity', label: 'Physically active', hint: 'Any exercise in the past 30 days, outside work', options: yesNo },
          { type: 'choice', name: 'difficulty_walking', label: 'Difficulty walking', hint: 'Serious difficulty walking or climbing stairs', options: yesNo },
        ],
      },
      {
        title: 'Has a doctor ever told you that you have…',
        icon: 'i-lucide-stethoscope',
        fields: [
          { type: 'choice', name: 'high_blood_pressure', label: 'High blood pressure', options: yesNo },
          { type: 'choice', name: 'high_cholesterol', label: 'High cholesterol', options: yesNo },
          { type: 'choice', name: 'heart_disease', label: 'Heart disease', hint: 'Coronary heart disease or a heart attack', options: yesNo },
        ],
      },
    ],
  },
}

/**
 * The survey form for a live version from before NHANES. It learned from a CDC phone survey,
 * without the question about family. Can go once no such version is in use.
 */
const phoneSurvey: PredictionModel = {
  ...models.survey,
  summary: 'Nine questions. CDC phone survey of 253,680 US adults.',
  meaning: percent => `In the survey, about ${percent} of people with answers like these reported diabetes or prediabetes.`,
  groups: models.survey.groups.map(group => ({ ...group, fields: group.fields.filter(field => field.name !== 'family_history') })),
}

/** The form that fits the data behind the live version. */
export const modelFor = (id: ModelId, datasets: Record<string, string | null>) =>
  id === 'survey' && datasets.survey === null ? phoneSurvey : models[id]

export const modelList = Object.values(models)

export const fieldsOf = (model: PredictionModel) => model.groups.flatMap(group => group.fields)

function fieldSchema(field: HealthField) {
  // A cleared input holds an empty string.
  const emptyToUndefined = (value: unknown) => (value === '' || value === null ? undefined : value)
  if (field.type === 'choice') {
    const allowed = field.options.map(option => option.value)
    return z.preprocess(emptyToUndefined, z.any().refine(value => allowed.includes(value), 'Choose an answer'))
  }
  const range = `Enter a value from ${field.min} to ${field.max}`
  let number = z.number({ error: `Enter ${field.decimals ? 'a number' : 'a whole number'}` })
    .min(field.min, range)
    .max(field.max, range)
  if (!field.decimals) number = number.int('Enter a whole number')
  return z.preprocess(emptyToUndefined, field.optional ? number.optional() : number)
}

export const schemaOfFields = (fields: HealthField[]) =>
  z.object(Object.fromEntries(fields.map(field => [field.name, fieldSchema(field)])))

export const schemaOf = (model: PredictionModel) => schemaOfFields(fieldsOf(model))

export function formatValue(field: HealthField, value: unknown) {
  if (value === undefined || value === null) return 'Not given'
  if (field.type === 'choice') return field.options.find(option => option.value === value)?.label ?? String(value)
  return field.unit ? `${value} ${field.unit}` : String(value)
}

export function riskLabel(model: PredictionModel, higher: boolean, highForAge = false) {
  if (highForAge) return 'High for your age'
  return higher ? model.higherLabel : model.lowerLabel
}

/** Compares an estimate with the average for people of the same age. */
export function compareWithAge(probability: number, average: number) {
  const times = probability / average
  const shown = `(${formatPercent(average)})`
  if (times >= 1.2) return `That is ${times.toFixed(1).replace('.0', '')} times the average for your age ${shown}.`
  if (times <= 0.8) return `That is below the average for your age ${shown}.`
  return `That is close to the average for your age ${shown}.`
}

export function formatPercent(probability: number) {
  const percent = Math.round(probability * 100)
  if (percent < 1) return '<1%'
  if (percent > 99) return '>99%'
  return `${percent}%`
}
