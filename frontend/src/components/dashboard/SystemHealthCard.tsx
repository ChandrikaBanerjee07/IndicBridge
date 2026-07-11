import { Card } from '../common/Card'
import { StatusBadge } from '../common/StatusBadge'
import { LoadingSkeleton } from '../common/LoadingSkeleton'
import { useHealth } from '../../store/HealthContext'

export function SystemHealthCard() {
  const { health, isLoading, error, refetch } = useHealth()

  return (
    <Card>
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-lg font-semibold">System Health</h2>
        <button type="button" onClick={refetch} className="text-sm text-brand-600 hover:underline dark:text-brand-100">
          Refresh
        </button>
      </div>

      {isLoading && !health && (
        <div className="space-y-2">
          <LoadingSkeleton className="h-4 w-3/4" />
          <LoadingSkeleton className="h-4 w-1/2" />
          <LoadingSkeleton className="h-4 w-2/3" />
        </div>
      )}

      {error && !health && <StatusBadge ok={false} label={error} />}

      {health && (
        <dl className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <dt className="text-gray-500 dark:text-gray-400">Backend</dt>
            <dd className="mt-1">
              <StatusBadge ok={health.api === 'healthy'} label={health.api} />
            </dd>
          </div>
          <div>
            <dt className="text-gray-500 dark:text-gray-400">MongoDB</dt>
            <dd className="mt-1">
              <StatusBadge ok={health.mongodb === 'healthy'} label={health.mongodb} severity="warning" />
            </dd>
            {health.mongodb !== 'healthy' && (
              <p className="mt-1 text-xs text-gray-400">
                Optional — translation, speech, OCR, and documents all work without it.
              </p>
            )}
          </div>
          <div>
            <dt className="text-gray-500 dark:text-gray-400">Translation Engine</dt>
            <dd className="mt-1 font-medium capitalize">{health.translationEngine}</dd>
          </div>
          <div>
            <dt className="text-gray-500 dark:text-gray-400">Models Loaded</dt>
            <dd className="mt-1 font-medium">{health.modelsLoaded} / 3</dd>
          </div>
          <div>
            <dt className="text-gray-500 dark:text-gray-400">Cache Capacity</dt>
            <dd className="mt-1 font-medium">{health.cacheSize}</dd>
          </div>
          <div>
            <dt className="text-gray-500 dark:text-gray-400">Device</dt>
            <dd className="mt-1 font-medium uppercase">{health.device}</dd>
          </div>
        </dl>
      )}
    </Card>
  )
}
