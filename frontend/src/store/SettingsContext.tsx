import { createContext, useContext, useMemo, useState } from 'react'
import type { ReactNode } from 'react'
import type { AppSettings } from '../types/settings'
import { DEFAULT_SETTINGS } from '../types/settings'
import { readStorage, writeStorage } from '../utils/storage'

const STORAGE_KEY = 'indicbridge:settings'

interface SettingsContextValue {
  settings: AppSettings
  updateSettings: (patch: Partial<AppSettings>) => void
  resetSettings: () => void
}

const SettingsContext = createContext<SettingsContextValue | null>(null)

export function SettingsProvider({ children }: { children: ReactNode }) {
  const [settings, setSettings] = useState<AppSettings>(() =>
    readStorage(STORAGE_KEY, DEFAULT_SETTINGS),
  )

  const updateSettings = (patch: Partial<AppSettings>) => {
    setSettings((current) => {
      const next = { ...current, ...patch }
      writeStorage(STORAGE_KEY, next)
      return next
    })
  }

  const resetSettings = () => {
    setSettings(DEFAULT_SETTINGS)
    writeStorage(STORAGE_KEY, DEFAULT_SETTINGS)
  }

  const value = useMemo(() => ({ settings, updateSettings, resetSettings }), [settings])

  return <SettingsContext.Provider value={value}>{children}</SettingsContext.Provider>
}

export function useSettings(): SettingsContextValue {
  const context = useContext(SettingsContext)
  if (!context) throw new Error('useSettings must be used within a SettingsProvider')
  return context
}
