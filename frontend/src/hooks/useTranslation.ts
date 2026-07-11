import { useState } from 'react'
import { ApiError } from '../services/apiClient'
import { detectLanguage, translateText } from '../services/translationService'
import { useHistory } from '../store/HistoryContext'
import type { TranslationResult } from '../types/translation'

interface UseTranslationResult {
  result: TranslationResult | null
  isTranslating: boolean
  error: string | null
  translate: (sourceLanguage: string, targetLanguage: string, text: string) => Promise<void>
  clear: () => void
}

export function useTranslation(): UseTranslationResult {
  const [result, setResult] = useState<TranslationResult | null>(null)
  const [isTranslating, setIsTranslating] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const { addEntry } = useHistory()

  const translate = async (sourceLanguage: string, targetLanguage: string, text: string) => {
    setIsTranslating(true)
    setError(null)

    try {
      const [translation, detection] = await Promise.all([
        translateText(sourceLanguage, targetLanguage, text),
        detectLanguage(text).catch(() => null),
      ])

      setResult(translation)
      addEntry({
        sourceLanguage: translation.sourceLanguage,
        targetLanguage: translation.targetLanguage,
        sourceText: translation.originalText,
        translatedText: translation.translatedText,
        detectedLanguage: translation.detectedLanguage,
        detectionConfidence: detection?.confidence ?? null,
      })
    } catch (err) {
      setResult(null)
      setError(err instanceof ApiError ? err.message : 'Translation failed. Please try again.')
    } finally {
      setIsTranslating(false)
    }
  }

  const clear = () => {
    setResult(null)
    setError(null)
  }

  return { result, isTranslating, error, translate, clear }
}
