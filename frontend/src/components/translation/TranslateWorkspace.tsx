import { useEffect, useRef, useState } from 'react'
import { useLocation } from 'react-router-dom'
import { Star } from 'lucide-react'
import { Card } from '../common/Card'
import { Spinner } from '../common/Spinner'
import { LanguageSelect } from './LanguageSelect'
import { SwapLanguagesButton } from './SwapLanguagesButton'
import { ExportMenu } from './ExportMenu'
import { ConfidencePanel } from './ConfidencePanel'
import { useLanguages } from '../../store/LanguagesContext'
import { useTranslation } from '../../hooks/useTranslation'
import { useKeyboardShortcuts } from '../../hooks/useKeyboardShortcuts'
import { useSettings } from '../../store/SettingsContext'
import { useHistory } from '../../store/HistoryContext'
import { useToast } from '../../store/ToastContext'
import { AUTO_DETECT } from '../../types/translation'
import { countWords, formatDuration } from '../../utils/formatters'

const MAX_CHARACTERS = 5000

interface LocationState {
  prefillText?: string
}

export function TranslateWorkspace() {
  const { languages, error: languagesError } = useLanguages()
  const { result, isTranslating, error, translate, clear } = useTranslation()
  const { settings } = useSettings()
  const { entries, toggleFavorite } = useHistory()
  const { showToast } = useToast()
  const location = useLocation()

  const [sourceLanguage, setSourceLanguage] = useState(settings.defaultSourceLanguage)
  const [targetLanguage, setTargetLanguage] = useState(settings.defaultTargetLanguage)
  const [inputText, setInputText] = useState(() => (location.state as LocationState | null)?.prefillText ?? '')
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    textareaRef.current?.focus()
  }, [])

  const handleTranslate = () => {
    if (!inputText.trim() || isTranslating) return
    void translate(sourceLanguage, targetLanguage, inputText)
  }

  const handleSwap = () => {
    if (sourceLanguage === AUTO_DETECT) return
    const previousSource = sourceLanguage
    setSourceLanguage(targetLanguage)
    setTargetLanguage(previousSource)
    if (result?.translatedText) setInputText(result.translatedText)
  }

  const handleClear = () => {
    setInputText('')
    clear()
  }

  const handleCopy = async () => {
    if (!result?.translatedText) return
    await navigator.clipboard.writeText(result.translatedText)
    showToast('Translation copied to clipboard', 'success')
  }

  const handleShare = async () => {
    if (!result?.translatedText) return
    const shareText = `${result.originalText} → ${result.translatedText}`
    if (navigator.share) {
      try {
        await navigator.share({ text: shareText, title: 'IndicBridge Translation' })
      } catch {
        // user cancelled the share sheet — not an error
      }
      return
    }
    await navigator.clipboard.writeText(shareText)
    showToast('Sharing not supported here — copied instead', 'info')
  }

  const latestEntry = entries[0]
  const isLatestEntryForThisResult =
    latestEntry && result && latestEntry.translatedText === result.translatedText && latestEntry.sourceText === result.originalText

  const handleFavorite = () => {
    if (isLatestEntryForThisResult) {
      toggleFavorite(latestEntry.id)
      showToast(latestEntry.favorite ? 'Removed from favorites' : 'Added to favorites', 'success')
    }
  }

  useKeyboardShortcuts([
    { key: 'Enter', ctrlOrCmd: true, handler: handleTranslate },
    { key: 's', ctrlOrCmd: true, shift: true, handler: handleSwap },
  ])

  return (
    <div className="animate-fade-in space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Translate</h1>
        <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
          Neural machine translation across 11 languages, powered by IndicTrans2.
        </p>
      </div>

      <Card>
        <div className="flex items-end gap-3">
          <LanguageSelect
            label="From"
            languages={languages}
            value={sourceLanguage}
            onChange={setSourceLanguage}
            allowAutoDetect
          />
          <SwapLanguagesButton onSwap={handleSwap} />
          <LanguageSelect label="To" languages={languages} value={targetLanguage} onChange={setTargetLanguage} />
        </div>
        {languagesError && <p className="mt-1 text-xs text-red-600 dark:text-red-400">{languagesError}</p>}

        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          <div>
            <textarea
              ref={textareaRef}
              className="h-56 w-full resize-none rounded-lg border border-gray-300 bg-white p-3 text-sm dark:border-gray-700 dark:bg-gray-800"
              placeholder="Enter text to translate... (Ctrl+Enter to translate)"
              aria-label="Text to translate"
              value={inputText}
              maxLength={MAX_CHARACTERS}
              onChange={(event) => setInputText(event.target.value)}
            />
            <div className="mt-1 flex justify-between text-xs text-gray-400">
              <span>{countWords(inputText)} words</span>
              <span>
                {inputText.length} / {MAX_CHARACTERS}
              </span>
            </div>
          </div>

          <div>
            <div className="relative h-56 w-full overflow-y-auto rounded-lg border border-gray-200 bg-gray-50 p-3 text-sm dark:border-gray-800 dark:bg-gray-900">
              {isTranslating && (
                <div className="absolute inset-0 flex items-center justify-center gap-2 bg-gray-50/80 text-gray-500 dark:bg-gray-900/80">
                  <Spinner /> Translating…
                </div>
              )}
              {!isTranslating && (result?.translatedText || <span className="text-gray-400">Translation will appear here</span>)}
            </div>
            <div className="mt-1 flex items-center justify-between text-xs text-gray-400">
              <span>
                {result ? `${formatDuration(result.processingTimeMs)}${result.cacheHit ? ' (cached)' : ''}` : ''}
                {result?.detectedLanguage ? ` · detected: ${result.detectedLanguage.toUpperCase()}` : ''}
              </span>
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={handleFavorite}
                  disabled={!isLatestEntryForThisResult}
                  aria-label="Toggle favorite"
                  className={`disabled:opacity-30 ${
                    latestEntry?.favorite && isLatestEntryForThisResult
                      ? 'text-amber-500'
                      : 'hover:text-amber-500'
                  }`}
                >
                  <Star
                    className="h-4 w-4"
                    fill={latestEntry?.favorite && isLatestEntryForThisResult ? 'currentColor' : 'none'}
                    aria-hidden="true"
                  />
                </button>
                <button type="button" onClick={() => void handleShare()} disabled={!result} className="hover:text-brand-600 disabled:opacity-30">
                  Share
                </button>
                <button type="button" onClick={() => void handleCopy()} disabled={!result} className="hover:text-brand-600 disabled:opacity-30">
                  Copy
                </button>
              </div>
            </div>
          </div>
        </div>

        {result && (
          <div className="mt-4 space-y-3 border-t border-gray-200 pt-4 dark:border-gray-800">
            <ExportMenu
              key={`export-${result.translatedText}`}
              sourceText={result.originalText}
              translatedText={result.translatedText}
              sourceLanguage={result.sourceLanguage}
              targetLanguage={result.targetLanguage}
            />
            <ConfidencePanel
              key={`confidence-${result.translatedText}`}
              sourceLanguage={result.sourceLanguage}
              targetLanguage={result.targetLanguage}
              text={result.originalText}
            />
          </div>
        )}

        {error && <p className="mt-3 text-sm text-red-600 dark:text-red-400">{error}</p>}

        <div className="mt-4 flex gap-3">
          <button
            type="button"
            onClick={handleTranslate}
            disabled={isTranslating || !inputText.trim()}
            className="flex items-center gap-2 rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700 disabled:opacity-50"
          >
            {isTranslating && <Spinner />}
            Translate
          </button>
          <button
            type="button"
            onClick={handleClear}
            className="rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800"
          >
            Clear
          </button>
        </div>
      </Card>
    </div>
  )
}
