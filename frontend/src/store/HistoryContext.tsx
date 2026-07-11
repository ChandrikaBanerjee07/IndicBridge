import { createContext, useContext, useMemo, useState } from 'react'
import type { ReactNode } from 'react'
import type { HistoryEntry } from '../types/history'
import { readStorage, writeStorage } from '../utils/storage'

const STORAGE_KEY = 'indicbridge:history'
const MAX_ENTRIES = 200

interface HistoryContextValue {
  entries: HistoryEntry[]
  addEntry: (entry: Omit<HistoryEntry, 'id' | 'createdAt' | 'favorite'>) => void
  removeEntry: (id: string) => void
  toggleFavorite: (id: string) => void
  clearHistory: () => void
}

const HistoryContext = createContext<HistoryContextValue | null>(null)

export function HistoryProvider({ children }: { children: ReactNode }) {
  const [entries, setEntries] = useState<HistoryEntry[]>(() => readStorage(STORAGE_KEY, []))

  const persist = (next: HistoryEntry[]) => {
    setEntries(next)
    writeStorage(STORAGE_KEY, next)
  }

  const addEntry: HistoryContextValue['addEntry'] = (entry) => {
    const newEntry: HistoryEntry = {
      ...entry,
      id: crypto.randomUUID(),
      createdAt: new Date().toISOString(),
      favorite: false,
    }
    persist([newEntry, ...entries].slice(0, MAX_ENTRIES))
  }

  const removeEntry = (id: string) => {
    persist(entries.filter((entry) => entry.id !== id))
  }

  const toggleFavorite = (id: string) => {
    persist(entries.map((entry) => (entry.id === id ? { ...entry, favorite: !entry.favorite } : entry)))
  }

  const clearHistory = () => {
    persist([])
  }

  const value = useMemo(
    () => ({ entries, addEntry, removeEntry, toggleFavorite, clearHistory }),
    [entries],
  )

  return <HistoryContext.Provider value={value}>{children}</HistoryContext.Provider>
}

export function useHistory(): HistoryContextValue {
  const context = useContext(HistoryContext)
  if (!context) throw new Error('useHistory must be used within a HistoryProvider')
  return context
}
