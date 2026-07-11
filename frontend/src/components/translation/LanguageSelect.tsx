import type { Language } from '../../types/language'
import { AUTO_DETECT } from '../../types/translation'

interface LanguageSelectProps {
  label: string
  languages: Language[]
  value: string
  onChange: (code: string) => void
  allowAutoDetect?: boolean
}

export function LanguageSelect({ label, languages, value, onChange, allowAutoDetect = false }: LanguageSelectProps) {
  return (
    <label className="flex flex-1 flex-col gap-1 text-sm">
      <span className="text-gray-500 dark:text-gray-400">{label}</span>
      <select
        className="rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm dark:border-gray-700 dark:bg-gray-800"
        value={value}
        onChange={(event) => onChange(event.target.value)}
      >
        {allowAutoDetect && <option value={AUTO_DETECT}>Auto Detect</option>}
        {languages.map((language) => (
          <option key={language.code} value={language.code}>
            {language.displayName}
          </option>
        ))}
      </select>
    </label>
  )
}
