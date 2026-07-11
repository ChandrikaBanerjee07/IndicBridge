import { StatsGrid } from '../components/dashboard/StatsGrid'
import { LanguageUsageChart } from '../components/dashboard/LanguageUsageChart'
import { TranslationCountChart } from '../components/dashboard/TranslationCountChart'
import { RecentActivity } from '../components/dashboard/RecentActivity'
import { SystemHealthCard } from '../components/dashboard/SystemHealthCard'
import { QuickTranslateCard } from '../components/dashboard/QuickTranslateCard'

export function DashboardPage() {
  return (
    <div className="animate-fade-in space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Dashboard</h1>
        <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
          An overview of your IndicBridge activity and system status.
        </p>
      </div>

      <StatsGrid />

      <QuickTranslateCard />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <LanguageUsageChart />
        <TranslationCountChart />
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <RecentActivity />
        <SystemHealthCard />
      </div>
    </div>
  )
}
