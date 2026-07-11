import type { HistorySortKey } from '../../types/history'

interface HistoryToolbarProps {
  search: string
  onSearchChange: (value: string) => void
  favoritesOnly: boolean
  onFavoritesOnlyChange: (value: boolean) => void
  sortKey: HistorySortKey
  onSortKeyChange: (value: HistorySortKey) => void
  onClearAll: () => void
  hasEntries: boolean
}

export function HistoryToolbar({
  search,
  onSearchChange,
  favoritesOnly,
  onFavoritesOnlyChange,
  sortKey,
  onSortKeyChange,
  onClearAll,
  hasEntries,
}: HistoryToolbarProps) {
  return (
    <div className="glass-card flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
      <div className="flex flex-1 flex-col gap-3 sm:flex-row sm:items-center">
        <input
          type="search"
          value={search}
          onChange={(event) => onSearchChange(event.target.value)}
          placeholder="Search history..."
          aria-label="Search history"
          className="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm sm:max-w-xs dark:border-gray-700 dark:bg-gray-800"
        />
        <label className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-300">
          <input
            type="checkbox"
            checked={favoritesOnly}
            onChange={(event) => onFavoritesOnlyChange(event.target.checked)}
          />
          Favorites only
        </label>
        <select
          value={sortKey}
          onChange={(event) => onSortKeyChange(event.target.value as HistorySortKey)}
          className="rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm dark:border-gray-700 dark:bg-gray-800"
        >
          <option value="newest">Newest first</option>
          <option value="oldest">Oldest first</option>
          <option value="source-az">Source language A-Z</option>
          <option value="target-az">Target language A-Z</option>
        </select>
      </div>
      <button
        type="button"
        onClick={onClearAll}
        disabled={!hasEntries}
        className="rounded-lg border border-red-300 px-3 py-2 text-sm font-medium text-red-600 hover:bg-red-50 disabled:opacity-40 dark:border-red-800 dark:text-red-400 dark:hover:bg-red-900/20"
      >
        Clear all
      </button>
    </div>
  )
}
