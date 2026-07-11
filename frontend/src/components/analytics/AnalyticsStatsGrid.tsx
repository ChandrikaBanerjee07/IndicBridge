import { Clock, Globe, Trophy, Zap } from 'lucide-react'
import { StatCard } from '../common/StatCard'
import type { AnalyticsSummary } from '../../types/analytics'
import { formatDuration } from '../../utils/formatters'

interface AnalyticsStatsGridProps {
  summary: AnalyticsSummary
}

export function AnalyticsStatsGrid({ summary }: AnalyticsStatsGridProps) {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <StatCard
        label="Total Translations"
        value={summary.totalTranslations.toLocaleString()}
        icon={<Globe className="h-6 w-6" aria-hidden="true" />}
      />
      <StatCard
        label="Cache Hit Ratio"
        value={`${(summary.cacheHitRatio * 100).toFixed(1)}%`}
        hint={`${summary.cacheHits} cached hits`}
        icon={<Zap className="h-6 w-6" aria-hidden="true" />}
      />
      <StatCard
        label="Avg Response Time"
        value={formatDuration(summary.averageResponseTimeMs)}
        icon={<Clock className="h-6 w-6" aria-hidden="true" />}
      />
      <StatCard
        label="Most Used Pair"
        value={summary.mostUsedLanguagePair ? summary.mostUsedLanguagePair.toUpperCase() : '—'}
        hint={`${summary.errorCount} errors · uptime ${Math.round(summary.uptimeSeconds)}s`}
        icon={<Trophy className="h-6 w-6" aria-hidden="true" />}
      />
    </div>
  )
}
