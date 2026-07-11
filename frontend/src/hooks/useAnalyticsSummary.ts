import { useCallback, useEffect, useState } from 'react'
import { getAnalyticsSummary } from '../services/analyticsService'
import type { AnalyticsSummary } from '../types/analytics'

interface UseAnalyticsSummaryResult {
  summary: AnalyticsSummary | null
  isLoading: boolean
  error: string | null
  refresh: () => void
}

export function useAnalyticsSummary(): UseAnalyticsSummaryResult {
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [refreshToken, setRefreshToken] = useState(0)

  const refresh = useCallback(() => setRefreshToken((token) => token + 1), [])

  useEffect(() => {
    let isMounted = true
    setIsLoading(true)

    getAnalyticsSummary()
      .then((result) => {
        if (isMounted) setSummary(result)
      })
      .catch(() => {
        if (isMounted) setError('Unable to load analytics summary')
      })
      .finally(() => {
        if (isMounted) setIsLoading(false)
      })

    return () => {
      isMounted = false
    }
  }, [refreshToken])

  return { summary, isLoading, error, refresh }
}
