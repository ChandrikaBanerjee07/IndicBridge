import { NavLink } from 'react-router-dom'
import {
  BarChart3,
  FileText,
  FlaskConical,
  History,
  Info,
  LayoutDashboard,
  Languages,
  Mic,
  ScanText,
  Settings,
} from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

interface SidebarProps {
  open: boolean
  onNavigate: () => void
}

const NAV_ITEMS: { to: string; label: string; icon: LucideIcon; end: boolean }[] = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/translate', label: 'Translate', icon: Languages, end: false },
  { to: '/speech', label: 'Speech', icon: Mic, end: false },
  { to: '/ocr', label: 'OCR', icon: ScanText, end: false },
  { to: '/documents', label: 'Documents', icon: FileText, end: false },
  { to: '/analytics', label: 'Analytics', icon: BarChart3, end: false },
  { to: '/benchmarks', label: 'Benchmarks', icon: FlaskConical, end: false },
  { to: '/history', label: 'History', icon: History, end: false },
  { to: '/settings', label: 'Settings', icon: Settings, end: false },
  { to: '/about', label: 'About', icon: Info, end: false },
]

export function Sidebar({ open, onNavigate }: SidebarProps) {
  return (
    <>
      {open && (
        <div className="fixed inset-0 z-20 bg-black/30 md:hidden" onClick={onNavigate} aria-hidden="true" />
      )}
      <aside
        className={`glass-card fixed top-20 bottom-2 left-2 z-20 w-60 -translate-x-[120%] overflow-y-auto rounded-2xl p-4 transition-transform duration-200 md:sticky md:top-[5.5rem] md:mb-4 md:h-[calc(100vh-6.5rem)] md:translate-x-0 ${
          open ? 'translate-x-0' : ''
        }`}
      >
        <nav className="flex flex-col gap-1">
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              onClick={onNavigate}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-brand-600 text-white'
                    : 'text-gray-600 hover:bg-gray-100 dark:text-gray-300 dark:hover:bg-gray-800'
                }`
              }
            >
              <item.icon className="h-4 w-4 shrink-0" aria-hidden="true" />
              {item.label}
            </NavLink>
          ))}
        </nav>
      </aside>
    </>
  )
}
