import { defineStore } from 'pinia'
import type { AdminState, Algorithm } from '~/types/admin'
import type { ServerModelId } from '~/types/diabetes'

const TOKEN_KEY = 'admin-token'
const POLL_MS = 2000

export const useAdminStore = defineStore('admin', () => {
  // Kept for this browser tab only. The page never renders on the server.
  const token = ref(sessionStorage.getItem(TOKEN_KEY))
  const state = ref<AdminState | null>(null)
  const error = ref<string | null>(null)
  const busy = ref(false)
  let timer: ReturnType<typeof setTimeout> | undefined

  const training = computed(() => state.value?.job?.status === 'running')

  function setToken(value: string | null) {
    token.value = value
    if (value) sessionStorage.setItem(TOKEN_KEY, value)
    else sessionStorage.removeItem(TOKEN_KEY)
  }

  function endSession() {
    stopPolling()
    setToken(null)
    state.value = null
  }

  async function call<T>(path: string, method: 'GET' | 'POST' = 'GET', body?: object) {
    const response = await $fetch<{ data: T }>(`/admin${path}`, {
      baseURL: useRuntimeConfig().public.apiBase,
      method,
      body,
      headers: token.value ? { Authorization: `Bearer ${token.value}` } : undefined,
    })
    return response.data
  }

  /** Runs an action and turns a failure into a message. */
  async function attempt(action: () => Promise<void>) {
    error.value = null
    busy.value = true
    try {
      await action()
    }
    catch (cause) {
      const { status, data } = (cause ?? {}) as { status?: number, data?: { detail?: unknown } }
      if (status === 401 && token.value) {
        endSession()
        error.value = 'Your session has ended. Sign in again.'
      }
      else if (!status) error.value = 'The server can\'t be reached. Check that it is running, then try again.'
      else error.value = typeof data?.detail === 'string' ? data.detail : 'Something went wrong. Please try again.'
    }
    finally {
      busy.value = false
    }
  }

  function stopPolling() {
    clearTimeout(timer)
    timer = undefined
  }

  async function refresh() {
    stopPolling()
    state.value = await call<AdminState>('/models')
    if (training.value) timer = setTimeout(load, POLL_MS)
  }

  const load = () => attempt(refresh)

  const login = (password: string) => attempt(async () => {
    const session = await call<{ token: string }>('/login', 'POST', { password })
    setToken(session.token)
    await refresh()
  })

  async function logout() {
    await attempt(async () => void await call('/logout', 'POST'))
    endSession()
    error.value = null
  }

  const train = (model: ServerModelId, algorithm: Algorithm) => attempt(async () => {
    await call(`/models/${model}/train`, 'POST', { algorithm })
    await refresh()
  })

  const makeLive = (model: ServerModelId, version: string) => attempt(async () => {
    await call(`/models/${model}/live`, 'POST', { version })
    await refresh()
  })

  const setVisible = (model: ServerModelId, visible: boolean) => attempt(async () => {
    await call(`/models/${model}/visible`, 'POST', { visible })
    await refresh()
  })

  return { token, state, error, busy, training, load, login, logout, train, makeLive, setVisible, stopPolling }
})
