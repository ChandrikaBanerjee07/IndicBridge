import { Star } from 'lucide-react'
import { Card } from '../common/Card'
import { CopyButton } from '../translation/CopyButton'
import { formatRelativeTime } from '../../utils/formatters'
import type { HistoryEntry } from '../../types/history'

interface HistoryItemProps {
  entry: HistoryEntry
  onToggleFavorite: (id: string) => void
  onDelete: (id: string) => void
  onRetranslate: (entry: HistoryEntry) => void
}

export function HistoryItem({ entry, onToggleFavorite, onDelete, onRetranslate }: HistoryItemProps) {
  return (
    <Card className="animate-fade-in">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0 flex-1">
          <div className="mb-1 text-xs font-medium text-gray-400 uppercase">
            {entry.sourceLanguage} → {entry.targetLanguage} · {formatRelativeTime(entry.createdAt)}
          </div>
          <p className="text-sm">{entry.sourceText}</p>
          <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">{entry.translatedText}</p>
        </div>
        <div className="flex shrink-0 flex-col items-end gap-2">
          <button
            type="button"
            onClick={() => onToggleFavorite(entry.id)}
            aria-label="Toggle favorite"
            className={entry.favorite ? 'text-amber-500' : 'text-gray-400 hover:text-amber-500'}
          >
            <Star className="h-4 w-4" fill={entry.favorite ? 'currentColor' : 'none'} aria-hidden="true" />
          </button>
          <div className="flex gap-1">
            <button
              type="button"
              onClick={() => onRetranslate(entry)}
              className="rounded-md border border-gray-300 px-2 py-1 text-xs hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800"
            >
              Re-translate
            </button>
            <CopyButton text={entry.translatedText} />
            <button
              type="button"
              onClick={() => onDelete(entry.id)}
              className="rounded-md border border-red-300 px-2 py-1 text-xs text-red-600 hover:bg-red-50 dark:border-red-800 dark:text-red-400 dark:hover:bg-red-900/20"
            >
              Delete
            </button>
          </div>
        </div>
      </div>
    </Card>
  )
}
