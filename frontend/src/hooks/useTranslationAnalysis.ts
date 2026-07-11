import { useState } from 'react'
import { analyzeTranslation } from '../services/translationService'
import { ApiError } from '../services/apiClient'
import type { TranslationAnalysisResult } from '../types/translation'

interface UseTranslationAnalysisResult {
  analysis: TranslationAnalysisResult | null
  isAnalyzing: boolean
  error: string | null
  analyze: (sourceLanguage: string, targetLanguage: string, text: string) => Promise<void>
  clear: () => void
}

export function useTranslationAnalysis(): UseTranslationAnalysisResult {
  const [analysis, setAnalysis] = useState<TranslationAnalysisResult | null>(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const analyze = async (sourceLanguage: string, targetLanguage: string, text: string) => {
    setIsAnalyzing(true)
    setError(null)
    try {
      const result = await analyzeTranslation(sourceLanguage, targetLanguage, text)
      setAnalysis(result)
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : 'Confidence analysis failed. This deeper analysis occasionally times out on certain text — the main translation above is unaffected.',
      )
    } finally {
      setIsAnalyzing(false)
    }
  }

  const clear = () => {
    setAnalysis(null)
    setError(null)
  }

  return { analysis, isAnalyzing, error, analyze, clear }
}
