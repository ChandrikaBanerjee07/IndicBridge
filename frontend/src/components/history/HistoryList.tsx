import type { HistoryEntry } from '../../types/history'
import { HistoryItem } from './HistoryItem'

interface HistoryListProps {
  entries: HistoryEntry[]
  onToggleFavorite: (id: string) => void
  onDelete: (id: string) => void
  onRetranslate: (entry: HistoryEntry) => void
}

export function HistoryList({ entries, onToggleFavorite, onDelete, onRetranslate }: HistoryListProps) {
  if (entries.length === 0) {
    return (
      <div className="glass-card p-8 text-center text-sm text-gray-500 dark:text-gray-400">
        No matching translations yet.
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {entries.map((entry) => (
        <HistoryItem
          key={entry.id}
          entry={entry}
          onToggleFavorite={onToggleFavorite}
          onDelete={onDelete}
          onRetranslate={onRetranslate}
        />
      ))}
    </div>
  )
}
