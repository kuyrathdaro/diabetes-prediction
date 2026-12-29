import type { ModelId } from '~/types/diabetes'

export type Algorithm = 'logistic' | 'boosting'

export interface Metrics {
  recall: number
  precision: number
  accuracy: number
  roc_auc: number
}

export interface ModelVersion {
  version: string
  algorithm: Algorithm
  trained_at: string
  rows: number
  cutoff: number
  metrics: Metrics
  dataset_sha256: string
  scikit_learn: string
}

export interface AdminModel {
  name: ModelId
  dataset: string
  dataset_ready: boolean
  /** The first is the default. */
  algorithms: Algorithm[]
  /** Whether visitors can use it. */
  visible: boolean
  live: string | null
  /** Newest first. */
  versions: ModelVersion[]
}

export interface TrainingJob {
  model: ModelId
  status: 'running' | 'done' | 'failed'
  version: string | null
}

export interface AdminState {
  models: AdminModel[]
  job: TrainingJob | null
}
