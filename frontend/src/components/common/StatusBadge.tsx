interface StatusBadgeProps {
  ok: boolean
  label: string
  /** Use 'warning' for a degraded-but-non-critical dependency (e.g. an optional
   * database being unreachable) so it reads as amber rather than a hard red
   * failure of the whole system. Only applies when ok is false. */
  severity?: 'error' | 'warning'
}

const STYLES = {
  ok: 'bg-green-100 text-green-800 dark:bg-green-900/40 dark:text-green-300',
  error: 'bg-red-100 text-red-800 dark:bg-red-900/40 dark:text-red-300',
  warning: 'bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-300',
}

const DOT_STYLES = {
  ok: 'bg-green-500',
  error: 'bg-red-500',
  warning: 'bg-amber-500',
}

export function StatusBadge({ ok, label, severity = 'error' }: StatusBadgeProps) {
  const state = ok ? 'ok' : severity

  return (
    <span className={`inline-flex items-center gap-2 rounded-full px-3 py-1 text-sm font-medium ${STYLES[state]}`}>
      <span className={`h-2 w-2 rounded-full ${DOT_STYLES[state]}`} />
      {label}
    </span>
  )
}
