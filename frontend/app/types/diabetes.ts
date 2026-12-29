/** Models on the server, with versions the admin can train and switch. */
export type ServerModelId = 'lab' | 'survey'

export type ModelId = ServerModelId | 'future'

/** Values sent to the API. Unmeasured values are left out. */
export type HealthValues = Record<string, number | string | boolean | undefined>

export interface Factor {
  feature: string
  /** Positive raises the estimated risk, negative lowers it. */
  impact: number
}

export interface PredictionResult {
  prediction: 0 | 1
  probability: number
  /** Estimates from here up count as higher risk. */
  cutoff: number
  /** Average for people of the same age. Missing for models that don't compare ages. */
  age_average: number | null
  /** Below the cut-off, but much higher than the average for this age. */
  high_for_age: boolean
  factors: Factor[]
  /** Which trained version made the estimate. */
  model_version: string
  /** Made by a model trained on made-up data. */
  demo: boolean
}

export interface PredictionResponse {
  message: string
  data: PredictionResult
}

export interface HistoryEntry {
  id: number
  date: string
  prediction: boolean
  /** The estimate only counted as higher for the person's age. */
  high_for_age?: boolean
  /** Missing on entries saved before the survey model: those are 'lab'. */
  model?: ModelId
  /** Which trained version made the estimate. Missing on older entries. */
  model_version?: string
  demo?: boolean
  /** Missing on entries saved by release 1.1.0 and earlier. */
  probability?: number
  /** The answers, stored next to the fields above. */
  [field: string]: unknown
}
