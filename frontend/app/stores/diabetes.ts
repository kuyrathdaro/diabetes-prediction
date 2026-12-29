import { defineStore } from 'pinia'
import { describeError, predictDiabetes } from '~/services/diabetes'
import { addHistory, clearHistory, deleteHistory, listHistory } from '~/services/history'
import type { HealthValues, HistoryEntry, PredictionResult } from '~/types/diabetes'

export const useDiabetesStore = defineStore('diabetes', () => {
  const values = ref<HealthValues | null>(null)
  const result = ref<PredictionResult | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)
  const historyError = ref<string | null>(null)
  const history = ref<HistoryEntry[]>([])

  async function predict(input: HealthValues) {
    loading.value = true
    error.value = null
    try {
      const prediction = await predictDiabetes(input)
      values.value = input
      result.value = prediction
    }
    catch (cause) {
      result.value = null
      error.value = describeError(cause)
      console.error('Prediction failed:', cause)
      return
    }
    finally {
      loading.value = false
    }

    await changeHistory(() => addHistory({
      ...input,
      prediction: result.value!.prediction === 1,
      probability: result.value!.probability,
      date: new Date().toISOString(),
    }), 'This estimate couldn\'t be saved to your history.')
  }

  function reset() {
    values.value = null
    result.value = null
    error.value = null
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

  return { values, result, loading, error, historyError, history, predict, reset, loadHistory, removeEntry, removeAll }
})
