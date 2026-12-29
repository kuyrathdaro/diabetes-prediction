import { defineStore } from 'pinia'
import { describeError, predictDiabetes } from '~/services/diabetes'
import { addHistory, clearHistory, deleteHistory, listHistory } from '~/services/history'
import type { HealthValues, HistoryEntry, ModelId, PredictionResult } from '~/types/diabetes'

/** One form and its latest estimate. */
interface Session {
  draft: HealthValues
  /** The values behind `result`; the draft may have changed since. */
  values: HealthValues | null
  result: PredictionResult | null
  loading: boolean
  error: string | null
}

const newSession = (): Session => ({ draft: {}, values: null, result: null, loading: false, error: null })

export const useDiabetesStore = defineStore('diabetes', () => {
  const modelId = ref<ModelId>('lab')
  // Each model keeps its own answers and result when the user switches.
  const sessions = ref<Record<ModelId, Session>>({ lab: newSession(), survey: newSession() })
  const historyError = ref<string | null>(null)
  const history = ref<HistoryEntry[]>([])

  const model = computed(() => models[modelId.value])
  const session = computed(() => sessions.value[modelId.value])

  async function predict(id: ModelId, input: HealthValues) {
    const target = sessions.value[id]
    target.loading = true
    target.error = null
    let result: PredictionResult
    try {
      result = await predictDiabetes(models[id].endpoint, input)
      target.values = input
      target.result = result
    }
    catch (cause) {
      target.result = null
      target.error = describeError(cause)
      console.error('Prediction failed:', cause)
      return
    }
    finally {
      target.loading = false
    }

    await changeHistory(() => addHistory({
      ...input,
      model: id,
      prediction: result.prediction === 1,
      probability: result.probability,
      date: new Date().toISOString(),
    }), 'This estimate couldn\'t be saved to your history.')
  }

  /** Clears the result and replaces the answers. */
  function fill(id: ModelId, draft: HealthValues) {
    sessions.value[id] = { ...newSession(), draft: { ...draft } }
    historyError.value = null
  }

  /** Runs a change, then reloads the list. Private browsing can block storage. */
  async function changeHistory(change: () => Promise<unknown>, message: string) {
    historyError.value = null
    try {
      await change()
      history.value = (await listHistory()).reverse()
    }
    catch (cause) {
      historyError.value = message
      console.error('History failed:', cause)
    }
  }

  const loadHistory = () => changeHistory(async () => {}, 'Your history couldn\'t be loaded.')
  const removeEntry = (id: number) => changeHistory(() => deleteHistory(id), 'That entry couldn\'t be deleted.')
  const removeAll = () => changeHistory(clearHistory, 'Your history couldn\'t be cleared.')

  return { modelId, model, session, sessions, historyError, history, predict, fill, loadHistory, removeEntry, removeAll }
})
