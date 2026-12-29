import { openDB } from 'idb'
import type { HistoryEntry } from '~/types/diabetes'

const DB_NAME = 'diabetes-db'
const STORE_NAME = 'history'

function openHistory() {
  // No version: opens whatever version earlier releases left in the browser.
  return openDB(DB_NAME, undefined, {
    upgrade(db) {
      db.createObjectStore(STORE_NAME, { keyPath: 'id', autoIncrement: true })
    },
  })
}

async function withHistory<T>(run: (db: Awaited<ReturnType<typeof openHistory>>) => Promise<T>) {
  const db = await openHistory()
  try {
    return await run(db)
  }
  finally {
    db.close()
  }
}

export const listHistory = () =>
  withHistory(db => db.getAll(STORE_NAME) as Promise<HistoryEntry[]>)

export const addHistory = (entry: Omit<HistoryEntry, 'id'>) =>
  withHistory(db => db.add(STORE_NAME, entry))

export const deleteHistory = (id: number) =>
  withHistory(db => db.delete(STORE_NAME, id))

export const clearHistory = () =>
  withHistory(db => db.clear(STORE_NAME))
