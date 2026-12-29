import type { ServerModelId } from '~/types/diabetes'

export type Algorithm = 'logistic' | 'boosting'

export interface Metrics {
  recall: number
  precision: number
  accuracy: number
  roc_auc: number
}

/** Results for people in the dataset that the model had not seen. */
export interface GroupCounts {
  /** What the groups are split by, such as Age. */
  by: string
  group: string
  people: number
  /** How many of them have diabetes. */
  cases: number
  /** How many the model counts as higher risk. */
  flagged: number
  /** How many of the cases it flagged. */
  found: number
}

export interface ModelVersion {
  version: string
  algorithm: Algorithm
  trained_at: string
  rows: number
  cutoff: number
  /** How many times the average for their age also counts as higher risk. */
  age_factor: number | null
  metrics: Metrics
  /** Missing for versions trained before groups were measured. */
  groups: GroupCounts[] | null
  dataset_sha256: string
  scikit_learn: string
}

export interface DailyCount {
  /** UTC date, such as 2026-12-29. */
  day: string
  count: number
}

export interface Activity {
  id: number
  at: string
  action: 'signed_in' | 'trained' | 'training_failed' | 'made_live' | 'shown' | 'hidden'
  source: 'admin' | 'command'
  model: ServerModelId | null
  version: string | null
}

export interface AdminModel {
  name: ServerModelId
  dataset: string
  dataset_ready: boolean
  /** The first is the default. */
  algorithms: Algorithm[]
  /** Whether visitors can use it. */
  visible: boolean
  live: string | null
  /** Newest first. */
  versions: ModelVersion[]
  /** The last 30 days, oldest first. */
  daily_estimates: DailyCount[]
  /** All estimates each version made. Versions without any are missing. */
  estimates_by_version: Record<string, number>
}

export interface TrainingJob {
  model: ServerModelId
  status: 'running' | 'done' | 'failed'
  version: string | null
}

export interface AdminState {
  models: AdminModel[]
  /** Newest first. */
  activity: Activity[]
  job: TrainingJob | null
  demo: boolean
}
