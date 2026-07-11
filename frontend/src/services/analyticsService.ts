import { apiClient } from './apiClient'
import type { AnalyticsSummary } from '../types/analytics'

interface AnalyticsSummaryResponseDto {
  total_translations: number
  cache_hits: number
  cache_hit_ratio: number
  average_response_time_ms: number
  language_pair_counts: Record<string, number>
  most_used_language_pair: string | null
  daily_activity: Record<string, number>
  error_count: number
  uptime_seconds: number
}

export async function getAnalyticsSummary(): Promise<AnalyticsSummary> {
  const { data } = await apiClient.get<AnalyticsSummaryResponseDto>('/analytics/summary')

  return {
    totalTranslations: data.total_translations,
    cacheHits: data.cache_hits,
    cacheHitRatio: data.cache_hit_ratio,
    averageResponseTimeMs: data.average_response_time_ms,
    languagePairCounts: data.language_pair_counts,
    mostUsedLanguagePair: data.most_used_language_pair,
    dailyActivity: data.daily_activity,
    errorCount: data.error_count,
    uptimeSeconds: data.uptime_seconds,
  }
}
