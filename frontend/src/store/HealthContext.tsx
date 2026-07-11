import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { getHealthStatus } from '../services/healthService'
import type { HealthStatus } from '../types/health'

const POLL_INTERVAL_MS = 15_000

interface HealthContextValue {
  health: HealthStatus | null
  isLoading: boolean
  error: string | null
  refetch: () => void
}

const HealthContext = createContext<HealthContextValue | null>(null)

export function HealthProvider({ children }: { children: ReactNode }) {
  const [health, setHealth] = useState<HealthStatus | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchHealth = useCallback(() => {
    getHealthStatus()
      .then((result) => {
        setHealth(result)
        setError(null)
      })
      .catch(() => {
        setError('Unable to reach the IndicBridge API')
      })
      .finally(() => {
        setIsLoading(false)
      })
  }, [])

  useEffect(() => {
    fetchHealth()
    const interval = setInterval(fetchHealth, POLL_INTERVAL_MS)
    return () => clearInterval(interval)
  }, [fetchHealth])

  return (
    <HealthContext.Provider value={{ health, isLoading, error, refetch: fetchHealth }}>
      {children}
    </HealthContext.Provider>
  )
}

export function useHealth(): HealthContextValue {
  const context = useContext(HealthContext)
  if (!context) throw new Error('useHealth must be used within a HealthProvider')
  return context
}
