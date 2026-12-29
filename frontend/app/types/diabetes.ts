export type FieldName =
  | 'pregnancies'
  | 'glucose'
  | 'blood_pressure'
  | 'skin_thickness'
  | 'insulin'
  | 'bmi'
  | 'diabetes_pedigree'
  | 'age'

/** Values sent to the API. Unmeasured values are left out. */
export type HealthValues = Partial<Record<FieldName, number>>

export interface Factor {
  feature: FieldName
  /** Positive raises the estimated risk, negative lowers it. */
  impact: number
}

export interface PredictionResult {
  prediction: 0 | 1
  probability: number
  factors: Factor[]
}

export interface PredictionResponse {
  message: string
  data: PredictionResult
}

export interface HistoryEntry extends HealthValues {
  id: number
  date: string
  prediction: boolean
  /** Missing on entries saved before version 2. */
  probability?: number
}
