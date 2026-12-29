import type { HealthValues, ModelId, PredictionResponse, PredictionResult } from '~/types/diabetes'

/** `whatIf`: the visitor only tries other values, so the server doesn't count it as an estimate. */
export async function predictDiabetes(endpoint: string, values: HealthValues, { whatIf = false } = {}): Promise<PredictionResult> {
  const { apiBase } = useRuntimeConfig().public
  const response = await $fetch<PredictionResponse>(endpoint, {
    baseURL: apiBase,
    method: 'POST',
    body: values,
    query: whatIf ? { what_if: true } : undefined,
  })
  return response.data
}

/**
 * The models visitors can use (the admin can turn one off), the data behind each,
 * and whether the server is in demo mode.
 */
export async function loadOptions(): Promise<{ visible: ModelId[], datasets: Record<string, string | null>, demo: boolean }> {
  const { apiBase } = useRuntimeConfig().public
  const response = await $fetch<{ data: { models: string[], datasets: Record<string, string | null>, demo: boolean } }>('/models', { baseURL: apiBase })
  const { models: names, datasets, demo } = response.data
  // The server doesn't know the options that the browser calculates itself.
  const visible = modelList.filter(({ id, calculate }) => calculate || names.includes(id)).map(({ id }) => id)
  return { visible, datasets, demo }
}

/** Turns a failed request into a message the user can act on. */
export function describeError(error: unknown): string {
  const { status } = (error ?? {}) as { status?: number }
  if (!status) return 'The prediction server can\'t be reached. Check that it is running, then try again.'
  if (status === 403) return 'This option is turned off right now. Reload the page to see what is available.'
  if (status === 422) return 'The server rejected one of the values. Check them and try again.'
  if (status === 503) return 'The server isn\'t ready to make estimates yet. Please try again later.'
  return 'The server had a problem making the estimate. Please try again.'
}
