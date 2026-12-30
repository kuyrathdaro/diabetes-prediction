import { defineStore } from 'pinia'
import { describeError, loadOptions, predictDiabetes } from '~/services/diabetes'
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
  /** The models on offer. All, until the server says otherwise. */
  const visible = ref<ModelId[]>(modelList.map(model => model.id))
  /** Whether the server runs on made-up data. */
  const demo = ref(false)
  // Each model keeps its own answers and result when the user switches.
  const sessions = ref<Record<ModelId, Session>>({ lab: newSession(), survey: newSession(), future: newSession() })
  /**
   * Whether the visitor agreed to send health values to the server. Asked on every visit and never saved,
   * so on a shared device nobody inherits someone else's answer.
   */
  const consent = ref(false)
  const historyError = ref<string | null>(null)
  const history = ref<HistoryEntry[]>([])

  const datasets = ref<Record<string, string | null>>({})
  const model = computed(() => modelFor(modelId.value, datasets.value))
  const session = computed(() => sessions.value[modelId.value])

  async function loadModels() {
    try {
      const options = await loadOptions()
      demo.value = options.demo
      datasets.value = options.datasets
      const names = options.visible
      if (!names.length) return
      visible.value = names
      if (!names.includes(modelId.value)) modelId.value = names[0]!
    }
    catch (cause) {
      // Keep showing all. The server still refuses a model that is off.
      console.error('Loading the options failed:', cause)
    }
  }

  async function predict(id: ModelId, input: HealthValues) {
    // The form asks for it. This makes sure that nothing is ever sent without it.
    if (models[id].endpoint && !consent.value) return
    const target = sessions.value[id]
    target.loading = true
    target.error = null
    let result: PredictionResult
    try {
      const { endpoint, calculate } = models[id]
      result = calculate ? calculate(input) : await predictDiabetes(endpoint, input)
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
      model_version: result.model_version,
      ...(result.demo && { demo: true }),
      ...(result.high_for_age && { high_for_age: true }),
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

  return { modelId, visible, datasets, demo, consent, loadModels, model, session, sessions, historyError, history, predict, fill, loadHistory, removeEntry, removeAll }
})
