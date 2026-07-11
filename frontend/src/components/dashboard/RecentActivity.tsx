import { Link } from 'react-router-dom'
import { Card } from '../common/Card'
import { useHistory } from '../../store/HistoryContext'
import { formatRelativeTime, truncate } from '../../utils/formatters'

export function RecentActivity() {
  const { entries } = useHistory()
  const recent = entries.slice(0, 5)

  return (
    <Card>
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-lg font-semibold">Recent Activity</h2>
        <Link to="/history" className="text-sm text-brand-600 hover:underline dark:text-brand-100">
          View all
        </Link>
      </div>
      {recent.length === 0 ? (
        <p className="text-sm text-gray-500 dark:text-gray-400">Nothing translated yet.</p>
      ) : (
        <ul className="divide-y divide-gray-100 dark:divide-gray-800">
          {recent.map((entry) => (
            <li key={entry.id} className="flex items-center justify-between gap-3 py-3 text-sm">
              <div className="min-w-0">
                <p className="truncate font-medium">{truncate(entry.sourceText, 60)}</p>
                <p className="truncate text-gray-500 dark:text-gray-400">{truncate(entry.translatedText, 60)}</p>
              </div>
              <div className="shrink-0 text-right text-xs text-gray-400">
                <div>
                  {entry.sourceLanguage.toUpperCase()} → {entry.targetLanguage.toUpperCase()}
                </div>
                <div>{formatRelativeTime(entry.createdAt)}</div>
              </div>
            </li>
          ))}
        </ul>
      )}
    </Card>
  )
}
