export const AUTO_DETECT = 'auto'

export interface TranslationResult {
  success: boolean
  sourceLanguage: string
  targetLanguage: string
  originalText: string
  translatedText: string
  model: string
  translationDirection: string
  processingTimeMs: number
  cacheHit: boolean
  timestamp: string
  detectedLanguage: string | null
}

export interface LanguageDetectionResult {
  detectedLanguage: string
  confidence: number
}

export interface TranslationAnalysisResult {
  success: boolean
  sourceLanguage: string
  targetLanguage: string
  translatedText: string
  alternatives: string[]
  confidence: number
  backTranslation: string
  similarityScore: number
}
