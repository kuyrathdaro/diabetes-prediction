export type UnitSystem = 'metric' | 'us'

type Measures = Record<string, number>

const number = (name: string, label: string, unit: string, min: number, max: number): NumberField =>
  ({ type: 'number', name, label, unit, min, max, decimals: true })

/** What the BMI calculator asks for, and how it gets to kilograms and metres. */
export const unitSystems: Record<UnitSystem, { label: string, fields: NumberField[], bmi: (values: Measures) => number }> = {
  metric: {
    label: 'cm, kg',
    fields: [number('height', 'Height', 'cm', 120, 230), number('weight', 'Weight', 'kg', 25, 350)],
    bmi: ({ height, weight }) => toBmi(weight!, height! / 100),
  },
  us: {
    label: 'ft, in, lb',
    fields: [
      number('feet', 'Height, feet', 'ft', 4, 7),
      number('inches', 'Height, inches', 'in', 0, 11.9),
      number('pounds', 'Weight', 'lb', 55, 770),
    ],
    bmi: ({ feet, inches, pounds }) => toBmi(pounds! * 0.45359237, (feet! * 12 + inches!) * 0.0254),
  },
}

/** Rounded to one decimal, like the BMI fields. */
const toBmi = (kilograms: number, metres: number) => Math.round(kilograms / metres ** 2 * 10) / 10
