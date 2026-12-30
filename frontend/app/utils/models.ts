import * as z from 'zod'
import type { HealthValues, HistoryEntry, ModelId, PredictionResult } from '~/types/diabetes'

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
  /** Opens in a menu, for long labels. */
  menu?: boolean
}

export type HealthField = NumberField | ChoiceField

export interface FieldGroup {
  title: string
  icon: string
  fields: HealthField[]
}

/** Either the server makes the estimate, or the browser does. */
type Estimator = { endpoint: string, calculate?: never } | { endpoint?: never, calculate: (values: HealthValues) => PredictionResult }

export type PredictionModel = Estimator & {
  id: ModelId
  name: string
  icon: string
  /** One line in the model picker. */
  summary: string
  /** Helps visitors choose. Must match the people in the data behind it. */
  guide: { tells: string, suits: string, suitsLess: string }
  groups: FieldGroup[]
  /** "Try an example" fills in one of these at random. Each form needs lower and higher risks. */
  samples: HealthValues[]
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
    guide: {
      tells: 'Your chance of having diabetes now, from lab results.',
      suits: 'Women from 21 who have the result of a 2-hour glucose tolerance test.',
      suitsLess: 'Men, because the study had only women, all of Pima heritage. Women from 60, because it had few of them.',
    },
    higherLabel: 'Higher estimated risk',
    lowerLabel: 'Lower estimated risk',
    meaning: percent => `In the study data, about ${percent} of people with a score like this had diabetes.`,
    cutoffLabel: percent => `${percent} cut-off`,
    // Real rows of the dataset. Insulin was not measured for everyone.
    samples: [
      { pregnancies: 1, glucose: 85, blood_pressure: 66, skin_thickness: 29, bmi: 26.6, diabetes_pedigree: 0.351, age: 31 },
      { pregnancies: 6, glucose: 148, blood_pressure: 72, skin_thickness: 35, bmi: 33.6, diabetes_pedigree: 0.627, age: 50 },
      { pregnancies: 1, glucose: 89, blood_pressure: 66, skin_thickness: 23, insulin: 94, bmi: 28.1, diabetes_pedigree: 0.167, age: 21 },
      { pregnancies: 2, glucose: 197, blood_pressure: 70, skin_thickness: 45, insulin: 543, bmi: 30.5, diabetes_pedigree: 0.158, age: 53 },
    ],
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
    guide: {
      tells: 'Your chance of having diabetes now, also if you don\'t know it yet.',
      suits: 'Men and women from 20 without lab results. Most questions are a simple yes or no.',
      suitsLess: 'Adults under 35, because it misses more cases at that age. People outside the US, because everyone in the survey lived there.',
    },
    higherLabel: 'Above-average estimated risk',
    lowerLabel: 'Below-average estimated risk',
    meaning: percent => `In the survey, about ${percent} of people with answers like these had diabetes. Some of them didn't know it.`,
    cutoffLabel: percent => `${percent} survey average`,
    samples: [
      { age: 35, sex: 'male', bmi: 23.5, general_health: 2, physical_activity: true, high_blood_pressure: false, high_cholesterol: false, heart_disease: false, difficulty_walking: false, family_history: false },
      { age: 62, sex: 'female', bmi: 33.5, general_health: 4, physical_activity: false, high_blood_pressure: true, high_cholesterol: true, heart_disease: false, difficulty_walking: false, family_history: true },
      { age: 48, sex: 'female', bmi: 26.4, general_health: 2, physical_activity: true, high_blood_pressure: false, high_cholesterol: true, heart_disease: false, difficulty_walking: false, family_history: false },
      { age: 71, sex: 'male', bmi: 30.2, general_health: 3, physical_activity: false, high_blood_pressure: true, high_cholesterol: true, heart_disease: true, difficulty_walking: true, family_history: false },
    ],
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
          { type: 'choice', name: 'physical_activity', label: 'Physically active', hint: 'Sport or exercise for 10 minutes or more in a normal week, outside work', options: yesNo },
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
  future: {
    id: 'future',
    calculate: calculateFindrisc,
    name: 'In the next 10 years',
    icon: 'i-lucide-calendar-clock',
    summary: 'Nine questions. Finnish test, for people without diabetes.',
    guide: {
      tells: 'Your chance of getting type 2 diabetes in the next 10 years. It doesn\'t tell you whether you have it now.',
      suits: 'Men and women from 35 to 64 without diabetes. You need a tape measure for your waist.',
      suitsLess: 'Younger and older people, and people outside Finland, because the study didn\'t include them.',
    },
    higherLabel: 'Raised risk in 10 years',
    lowerLabel: 'Low risk in 10 years',
    meaning: percent => `About ${percent} of people with a score like this get type 2 diabetes within 10 years.`,
    cutoffLabel: percent => `${percent} moderate risk`,
    samples: [
      { age: 41, sex: 'female', bmi: 23.1, waist: 76, daily_activity: true, daily_vegetables: true, blood_pressure_medicine: false, high_blood_sugar: false, relatives: 'none' },
      { age: 52, sex: 'female', bmi: 28.4, waist: 91, daily_activity: false, daily_vegetables: true, blood_pressure_medicine: false, high_blood_sugar: false, relatives: 'close' },
      { age: 47, sex: 'male', bmi: 26.5, waist: 96, daily_activity: true, daily_vegetables: false, blood_pressure_medicine: false, high_blood_sugar: false, relatives: 'distant' },
      { age: 60, sex: 'male', bmi: 31.2, waist: 106, daily_activity: false, daily_vegetables: false, blood_pressure_medicine: true, high_blood_sugar: false, relatives: 'close' },
    ],
    groups: [
      {
        title: 'About you',
        icon: 'i-lucide-user',
        fields: [
          { type: 'number', name: 'age', label: 'Age', unit: 'years', hint: 'The study followed ages 35 to 64', min: 18, max: 120 },
          { type: 'choice', name: 'sex', label: 'Sex', options: [{ label: 'Female', value: 'female' }, { label: 'Male', value: 'male' }] },
          { type: 'number', name: 'bmi', label: 'BMI', unit: 'kg/m²', hint: 'Healthy range: 18.5 to 24.9', min: 12, max: 80, decimals: true },
          { type: 'number', name: 'waist', label: 'Waist', unit: 'cm', hint: 'Below the ribs, level with the navel. 1 inch is 2.54 cm', min: 40, max: 250, decimals: true },
        ],
      },
      {
        title: 'Your habits',
        icon: 'i-lucide-salad',
        fields: [
          { type: 'choice', name: 'daily_activity', label: 'Active 30 minutes a day', hint: 'Work and daily routine count too', options: yesNo },
          { type: 'choice', name: 'daily_vegetables', label: 'Vegetables or fruit daily', hint: 'Berries count too', options: yesNo },
        ],
      },
      {
        title: 'Your health and family',
        icon: 'i-lucide-heart-pulse',
        fields: [
          { type: 'choice', name: 'blood_pressure_medicine', label: 'Blood pressure medicine', hint: 'Ever taken regularly', options: yesNo },
          { type: 'choice', name: 'high_blood_sugar', label: 'High blood sugar', hint: 'Ever found, such as in a check-up, an illness or pregnancy', options: yesNo },
          {
            type: 'choice',
            name: 'relatives',
            label: 'Relatives with diabetes',
            hint: 'Type 1 or 2. Choose the closest one',
            menu: true,
            options: [
              { label: 'None', value: 'none' },
              { label: 'Grandparent, aunt, uncle or cousin', value: 'distant' },
              { label: 'Parent, brother, sister or child', value: 'close' },
            ],
          },
        ],
      },
    ],
  },
}

const phoneSurveyHints: Record<string, string> = {
  age: 'The data covers ages 18 and over',
  physical_activity: 'Any exercise in the past 30 days, outside work',
}

/**
 * The survey form for a live version from before NHANES. It learned from a CDC phone survey,
 * without the question about family. Can go once no such version is in use.
 */
const phoneSurvey: PredictionModel = {
  ...models.survey,
  summary: 'Nine questions. CDC phone survey of 253,680 US adults.',
  guide: {
    ...models.survey.guide,
    tells: 'Your chance of having diabetes or prediabetes now. People who had it without knowing it count as healthy in this data.',
    suits: 'Men and women from 18 without lab results. Most questions are a simple yes or no.',
  },
  meaning: percent => `In the survey, about ${percent} of people with answers like these reported diabetes or prediabetes.`,
  groups: models.survey.groups.map(group => ({
    ...group,
    fields: group.fields
      .filter(field => field.name !== 'family_history')
      .map(field => (field.name in phoneSurveyHints ? { ...field, hint: phoneSurveyHints[field.name] } : field)),
  })),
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

export function historyLabel(model: PredictionModel, entry: HistoryEntry) {
  if (model.id === 'future') return `${findrisc(entry).level.label} in the next 10 years`
  return riskLabel(model, entry.prediction, entry.high_for_age)
}

export function riskLabel(model: PredictionModel, higher: boolean, highForAge = false) {
  if (highForAge) return 'High for your age'
  return higher ? model.higherLabel : model.lowerLabel
}

/** Compares an estimate with the average for people of the same age. */
export function compareWithAge(probability: number, average: number) {
  const times = probability / average
  const shown = `(${formatPercent(average)})`
  // Rounded down, so just under twice the average, which isn't flagged, never reads as twice.
  if (times >= 1.2) return `That is ${Math.floor(times * 10) / 10} times the average for your age ${shown}.`
  if (times <= 0.8) return `That is below the average for your age ${shown}.`
  return `That is close to the average for your age ${shown}.`
}

export function formatPercent(probability: number) {
  const percent = Math.round(probability * 100)
  if (percent < 1) return '<1%'
  if (percent > 99) return '>99%'
  return `${percent}%`
}
