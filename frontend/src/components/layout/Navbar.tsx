import { Link } from 'react-router-dom'
import { Menu, Monitor, Moon, Sun, Waypoints } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { useTheme } from '../../store/ThemeContext'

interface NavbarProps {
  onToggleSidebar: () => void
}

const THEME_CYCLE = { light: 'dark', dark: 'system', system: 'light' } as const

const THEME_ICON: Record<string, LucideIcon> = {
  light: Sun,
  dark: Moon,
  system: Monitor,
}

export function Navbar({ onToggleSidebar }: NavbarProps) {
  const { theme, setTheme } = useTheme()
  const ThemeIcon = THEME_ICON[theme]

  return (
    <header className="glass-card sticky top-0 z-30 mx-2 mt-2 flex items-center justify-between rounded-2xl px-4 py-3 sm:mx-4 sm:mt-4">
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onToggleSidebar}
          aria-label="Toggle navigation"
          className="rounded-lg p-2 text-gray-600 hover:bg-gray-100 md:hidden dark:text-gray-300 dark:hover:bg-gray-800"
        >
          <Menu className="h-5 w-5" aria-hidden="true" />
        </button>
        <Link to="/" className="flex items-center gap-2">
          <Waypoints className="h-6 w-6 text-brand-600 dark:text-brand-100" aria-hidden="true" />
          <span className="text-lg font-semibold tracking-tight">IndicBridge</span>
        </Link>
      </div>

      <div className="flex items-center gap-2">
        <span className="hidden text-sm text-gray-500 sm:inline dark:text-gray-400">
          AI Translation for Indian Languages
        </span>
        <button
          type="button"
          onClick={() => setTheme(THEME_CYCLE[theme])}
          aria-label={`Switch theme (current: ${theme})`}
          title={`Theme: ${theme}`}
          className="rounded-lg border border-gray-200 p-2 hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800"
        >
          <ThemeIcon className="h-4 w-4" aria-hidden="true" />
        </button>
      </div>
    </header>
  )
}
