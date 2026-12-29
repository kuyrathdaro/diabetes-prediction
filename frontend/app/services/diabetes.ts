import type { HealthValues, PredictionResponse, PredictionResult } from '~/types/diabetes'

export async function predictDiabetes(values: HealthValues): Promise<PredictionResult> {
  const { apiBase } = useRuntimeConfig().public
  const response = await $fetch<PredictionResponse>('/predict-diabetes', {
    baseURL: apiBase,
    method: 'POST',
    body: values,
  })
  return response.data
}

/** Turns a failed request into a message the user can act on. */
export function describeError(error: unknown): string {
  const { status, data } = (error ?? {}) as { status?: number, data?: { detail?: unknown } }
  if (!status) return 'The prediction server can\'t be reached. Check that it is running, then try again.'
  if (status === 422) return 'The server rejected one of the values. Check them and try again.'
  if (typeof data?.detail === 'string' && data.detail.includes('not found')) {
    return 'The model hasn\'t been trained yet. Train it on the server, then try again.'
  }
  return 'The server had a problem making the estimate. Please try again.'
}
