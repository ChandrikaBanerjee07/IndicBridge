// Thin, typed wrapper around localStorage so callers never touch JSON.parse/stringify
// directly and a corrupt/missing key degrades to a caller-supplied default
// instead of throwing.

export function readStorage<T>(key: string, fallback: T): T {
  try {
    const raw = window.localStorage.getItem(key)
    if (raw === null) return fallback
    return JSON.parse(raw) as T
  } catch {
    return fallback
  }
}

export function writeStorage<T>(key: string, value: T): void {
  try {
    window.localStorage.setItem(key, JSON.stringify(value))
  } catch {
    // Storage full or unavailable (private browsing) — fail silently, the
    // in-memory state still works for the current session.
  }
}
