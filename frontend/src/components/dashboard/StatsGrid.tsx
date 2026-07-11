import { Activity, Globe, Languages, Target } from 'lucide-react'
import { StatCard } from '../common/StatCard'
import { useDashboardStats } from '../../hooks/useDashboardStats'
import { useLanguages } from '../../store/LanguagesContext'
import { useHealth } from '../../store/HealthContext'

export function StatsGrid() {
  const stats = useDashboardStats()
  const { languages } = useLanguages()
  const { health, isLoading } = useHealth()

  const systemStatusValue = isLoading && !health ? '…' : health?.api === 'healthy' ? 'Healthy' : 'Degraded'

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <StatCard
        label="Total Translations"
        value={stats.totalTranslations.toLocaleString()}
        icon={<Globe className="h-6 w-6" aria-hidden="true" />}
        hint="Stored locally on this device"
      />
      <StatCard
        label="Supported Languages"
        value={String(languages.length || 11)}
        icon={<Languages className="h-6 w-6" aria-hidden="true" />}
        hint="Indian languages + English"
      />
      <StatCard
        label="Translation Accuracy"
        value={stats.averageConfidencePercent !== null ? `${stats.averageConfidencePercent}%` : '—'}
        icon={<Target className="h-6 w-6" aria-hidden="true" />}
        hint="Avg. language-detection confidence"
      />
      <StatCard
        label="System Status"
        value={systemStatusValue}
        icon={
          <Activity
            className={`h-6 w-6 ${health?.api === 'healthy' ? 'text-green-500' : 'text-red-500'}`}
            aria-hidden="true"
          />
        }
        hint={health ? `${health.modelsLoaded}/3 models loaded` : 'Checking...'}
      />
    </div>
  )
}
