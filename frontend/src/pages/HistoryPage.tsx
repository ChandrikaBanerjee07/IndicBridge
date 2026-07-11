import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useHistory } from '../store/HistoryContext'
import { useToast } from '../store/ToastContext'
import { HistoryToolbar } from '../components/history/HistoryToolbar'
import { HistoryList } from '../components/history/HistoryList'
import { ConfirmDialog } from '../components/feedback/ConfirmDialog'
import type { HistoryEntry, HistorySortKey } from '../types/history'

export function HistoryPage() {
  const { entries, toggleFavorite, removeEntry, clearHistory } = useHistory()
  const { showToast } = useToast()
  const navigate = useNavigate()

  const [search, setSearch] = useState('')
  const [favoritesOnly, setFavoritesOnly] = useState(false)
  const [sortKey, setSortKey] = useState<HistorySortKey>('newest')
  const [confirmClearOpen, setConfirmClearOpen] = useState(false)

  const filteredEntries = useMemo(() => {
    const query = search.trim().toLowerCase()
    const filtered = entries.filter((entry) => {
      if (favoritesOnly && !entry.favorite) return false
      if (!query) return true
      return entry.sourceText.toLowerCase().includes(query) || entry.translatedText.toLowerCase().includes(query)
    })

    return [...filtered].sort((a, b) => {
      switch (sortKey) {
        case 'oldest':
          return a.createdAt.localeCompare(b.createdAt)
        case 'source-az':
          return a.sourceLanguage.localeCompare(b.sourceLanguage)
        case 'target-az':
          return a.targetLanguage.localeCompare(b.targetLanguage)
        case 'newest':
        default:
          return b.createdAt.localeCompare(a.createdAt)
      }
    })
  }, [entries, search, favoritesOnly, sortKey])

  const handleDelete = (id: string) => {
    removeEntry(id)
    showToast('Translation removed from history', 'success')
  }

  const handleRetranslate = (entry: HistoryEntry) => {
    navigate('/translate', { state: { prefillText: entry.sourceText } })
  }

  return (
    <div className="animate-fade-in space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">History</h1>
        <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
          Your translations, stored locally on this device.
        </p>
      </div>

      <HistoryToolbar
        search={search}
        onSearchChange={setSearch}
        favoritesOnly={favoritesOnly}
        onFavoritesOnlyChange={setFavoritesOnly}
        sortKey={sortKey}
        onSortKeyChange={setSortKey}
        onClearAll={() => setConfirmClearOpen(true)}
        hasEntries={entries.length > 0}
      />

      <HistoryList
        entries={filteredEntries}
        onToggleFavorite={toggleFavorite}
        onDelete={handleDelete}
        onRetranslate={handleRetranslate}
      />

      <ConfirmDialog
        open={confirmClearOpen}
        title="Clear all history?"
        message="This permanently deletes every stored translation on this device. This cannot be undone."
        confirmLabel="Clear all"
        danger
        onConfirm={() => {
          clearHistory()
          setConfirmClearOpen(false)
          showToast('History cleared', 'success')
        }}
        onCancel={() => setConfirmClearOpen(false)}
      />
    </div>
  )
}
