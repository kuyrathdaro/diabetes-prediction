export type ModelId = 'lab' | 'survey'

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
  factors: Factor[]
}

export interface PredictionResponse {
  message: string
  data: PredictionResult
}

export interface HistoryEntry {
  id: number
  date: string
  prediction: boolean
  /** Missing on entries saved before the survey model: those are 'lab'. */
  model?: ModelId
  /** Missing on entries saved by release 1.1.0 and earlier. */
  probability?: number
  /** The answers, stored next to the fields above. */
  [field: string]: unknown
}
