import { useMemo } from 'react'
import { useHistory } from '../store/HistoryContext'

export interface LanguageUsageDatum {
  code: string
  count: number
}

export interface DailyCountDatum {
  date: string
  count: number
}

interface DashboardStats {
  totalTranslations: number
  languagesUsed: number
  favoriteCount: number
  averageConfidencePercent: number | null
  languageUsage: LanguageUsageDatum[]
  dailyCounts: DailyCountDatum[]
}

export function useDashboardStats(): DashboardStats {
  const { entries } = useHistory()

  return useMemo(() => {
    const languageCounts = new Map<string, number>()
    const dailyCounts = new Map<string, number>()
    let confidenceSum = 0
    let confidenceCount = 0

    for (const entry of entries) {
      languageCounts.set(entry.targetLanguage, (languageCounts.get(entry.targetLanguage) ?? 0) + 1)

      const day = entry.createdAt.slice(0, 10)
      dailyCounts.set(day, (dailyCounts.get(day) ?? 0) + 1)

      if (entry.detectionConfidence !== null) {
        confidenceSum += entry.detectionConfidence
        confidenceCount += 1
      }
    }

    const languageUsage: LanguageUsageDatum[] = Array.from(languageCounts.entries())
      .map(([code, count]) => ({ code, count }))
      .sort((a, b) => b.count - a.count)

    const dailyCounts7 = Array.from(dailyCounts.entries())
      .map(([date, count]) => ({ date, count }))
      .sort((a, b) => a.date.localeCompare(b.date))
      .slice(-7)

    return {
      totalTranslations: entries.length,
      languagesUsed: languageCounts.size,
      favoriteCount: entries.filter((entry) => entry.favorite).length,
      averageConfidencePercent: confidenceCount > 0 ? Math.round((confidenceSum / confidenceCount) * 100) : null,
      languageUsage,
      dailyCounts: dailyCounts7,
    }
  }, [entries])
}
