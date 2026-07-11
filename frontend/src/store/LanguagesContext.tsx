import { createContext, useContext, useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { getSupportedLanguages } from '../services/languageService'
import type { Language } from '../types/language'

interface LanguagesContextValue {
  languages: Language[]
  isLoading: boolean
  error: string | null
}

const LanguagesContext = createContext<LanguagesContextValue | null>(null)

export function LanguagesProvider({ children }: { children: ReactNode }) {
  const [languages, setLanguages] = useState<Language[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let isMounted = true

    getSupportedLanguages()
      .then((result) => {
        if (isMounted) setLanguages(result)
      })
      .catch(() => {
        if (isMounted) setError('Unable to load supported languages')
      })
      .finally(() => {
        if (isMounted) setIsLoading(false)
      })

    return () => {
      isMounted = false
    }
  }, [])

  return <LanguagesContext.Provider value={{ languages, isLoading, error }}>{children}</LanguagesContext.Provider>
}

export function useLanguages(): LanguagesContextValue {
  const context = useContext(LanguagesContext)
  if (!context) throw new Error('useLanguages must be used within a LanguagesProvider')
  return context
}
