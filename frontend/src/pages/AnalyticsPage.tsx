import { Card } from '../components/common/Card'
import { LoadingSkeleton } from '../components/common/LoadingSkeleton'
import { AnalyticsStatsGrid } from '../components/analytics/AnalyticsStatsGrid'
import { LanguagePairChart } from '../components/analytics/LanguagePairChart'
import { DailyActivityChart } from '../components/analytics/DailyActivityChart'
import { useAnalyticsSummary } from '../hooks/useAnalyticsSummary'

export function AnalyticsPage() {
  const { summary, isLoading, error, refresh } = useAnalyticsSummary()

  return (
    <div className="animate-fade-in space-y-6">
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Translation Analytics</h1>
          <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
            Live server-side metrics for this backend process's translation traffic.
          </p>
        </div>
        <button
          type="button"
          onClick={refresh}
          className="rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800"
        >
          Refresh
        </button>
      </div>

      {isLoading && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {Array.from({ length: 4 }).map((_, index) => (
            <LoadingSkeleton key={index} className="h-24 w-full" />
          ))}
        </div>
      )}

      {error && (
        <Card>
          <p className="text-sm text-red-600 dark:text-red-400">{error}</p>
        </Card>
      )}

      {summary && (
        <>
          <AnalyticsStatsGrid summary={summary} />
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <LanguagePairChart summary={summary} />
            <DailyActivityChart summary={summary} />
          </div>
        </>
      )}
    </div>
  )
}
