export interface AnalyticsSummary {
  totalTranslations: number
  cacheHits: number
  cacheHitRatio: number
  averageResponseTimeMs: number
  languagePairCounts: Record<string, number>
  mostUsedLanguagePair: string | null
  dailyActivity: Record<string, number>
  errorCount: number
  uptimeSeconds: number
}
