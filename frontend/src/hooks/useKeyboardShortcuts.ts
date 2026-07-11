import { useEffect } from 'react'

interface ShortcutConfig {
  key: string
  ctrlOrCmd?: boolean
  shift?: boolean
  handler: () => void
}

function matches(event: KeyboardEvent, shortcut: ShortcutConfig): boolean {
  const keyMatches = event.key.toLowerCase() === shortcut.key.toLowerCase()
  const ctrlMatches = shortcut.ctrlOrCmd ? event.ctrlKey || event.metaKey : true
  const shiftMatches = shortcut.shift ? event.shiftKey : true
  return keyMatches && ctrlMatches && shiftMatches
}

export function useKeyboardShortcuts(shortcuts: ShortcutConfig[]): void {
  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      const shortcut = shortcuts.find((candidate) => matches(event, candidate))
      if (shortcut) {
        event.preventDefault()
        shortcut.handler()
      }
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [shortcuts])
}
