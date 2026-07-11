import { useSettings } from '../store/SettingsContext'
import { useLanguages } from '../store/LanguagesContext'
import { useTheme } from '../store/ThemeContext'
import { useToast } from '../store/ToastContext'
import { Card } from '../components/common/Card'
import type { ThemeMode, TranslationQuality } from '../types/settings'

export function SettingsPage() {
  const { settings, updateSettings, resetSettings } = useSettings()
  const { theme, setTheme } = useTheme()
  const { languages, error: languagesError } = useLanguages()
  const { showToast } = useToast()

  const togglePreferredLanguage = (code: string) => {
    const isSelected = settings.preferredLanguages.includes(code)
    const next = isSelected
      ? settings.preferredLanguages.filter((current) => current !== code)
      : [...settings.preferredLanguages, code]
    updateSettings({ preferredLanguages: next })
  }

  return (
    <div className="animate-fade-in space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Settings</h1>
        <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">Personalize how IndicBridge works for you.</p>
      </div>

      <Card>
        <h2 className="mb-4 text-lg font-semibold">Appearance</h2>
        <div className="flex gap-2">
          {(['light', 'dark', 'system'] as ThemeMode[]).map((mode) => (
            <button
              key={mode}
              type="button"
              onClick={() => setTheme(mode)}
              className={`rounded-lg border px-4 py-2 text-sm capitalize ${
                theme === mode
                  ? 'border-brand-600 bg-brand-600 text-white'
                  : 'border-gray-300 hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800'
              }`}
            >
              {mode}
            </button>
          ))}
        </div>
      </Card>

      <Card>
        <h2 className="mb-4 text-lg font-semibold">Preferred Languages</h2>
        {languagesError && <p className="mb-2 text-xs text-red-600 dark:text-red-400">{languagesError}</p>}
        <div className="flex flex-wrap gap-2">
          {languages.map((language) => {
            const selected = settings.preferredLanguages.includes(language.code)
            return (
              <button
                key={language.code}
                type="button"
                onClick={() => togglePreferredLanguage(language.code)}
                className={`rounded-full border px-3 py-1.5 text-sm ${
                  selected
                    ? 'border-brand-600 bg-brand-50 text-brand-700 dark:bg-brand-900/30 dark:text-brand-100'
                    : 'border-gray-300 dark:border-gray-700'
                }`}
              >
                {language.displayName}
              </button>
            )
          })}
        </div>
      </Card>

      <Card>
        <h2 className="mb-4 text-lg font-semibold">Default Languages</h2>
        <div className="flex gap-4">
          <label className="flex flex-1 flex-col gap-1 text-sm">
            <span className="text-gray-500 dark:text-gray-400">Default source</span>
            <select
              value={settings.defaultSourceLanguage}
              onChange={(event) => updateSettings({ defaultSourceLanguage: event.target.value })}
              className="rounded-lg border border-gray-300 bg-white px-3 py-2 dark:border-gray-700 dark:bg-gray-800"
            >
              {languages.map((language) => (
                <option key={language.code} value={language.code}>
                  {language.displayName}
                </option>
              ))}
            </select>
          </label>
          <label className="flex flex-1 flex-col gap-1 text-sm">
            <span className="text-gray-500 dark:text-gray-400">Default target</span>
            <select
              value={settings.defaultTargetLanguage}
              onChange={(event) => updateSettings({ defaultTargetLanguage: event.target.value })}
              className="rounded-lg border border-gray-300 bg-white px-3 py-2 dark:border-gray-700 dark:bg-gray-800"
            >
              {languages.map((language) => (
                <option key={language.code} value={language.code}>
                  {language.displayName}
                </option>
              ))}
            </select>
          </label>
        </div>
      </Card>

      <Card>
        <h2 className="mb-4 text-lg font-semibold">Translation Quality</h2>
        <div className="flex gap-2">
          {(['fast', 'balanced', 'accurate'] as TranslationQuality[]).map((quality) => (
            <button
              key={quality}
              type="button"
              onClick={() => updateSettings({ translationQuality: quality })}
              className={`rounded-lg border px-4 py-2 text-sm capitalize ${
                settings.translationQuality === quality
                  ? 'border-brand-600 bg-brand-600 text-white'
                  : 'border-gray-300 hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800'
              }`}
            >
              {quality}
            </button>
          ))}
        </div>
        <p className="mt-3 text-xs text-gray-400">
          Saved as a preference — the backend currently applies one fixed beam size to every request regardless of
          this setting.
        </p>
      </Card>

      <Card>
        <h2 className="mb-4 text-lg font-semibold">Notifications</h2>
        <label className="flex items-center gap-3 text-sm">
          <input
            type="checkbox"
            checked={settings.notificationsEnabled}
            onChange={(event) => updateSettings({ notificationsEnabled: event.target.checked })}
          />
          Show toast notifications for translation results (errors always show)
        </label>
      </Card>

      <Card>
        <button
          type="button"
          onClick={() => {
            resetSettings()
            showToast('Settings reset to defaults', 'success')
          }}
          className="rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800"
        >
          Reset to defaults
        </button>
      </Card>
    </div>
  )
}
