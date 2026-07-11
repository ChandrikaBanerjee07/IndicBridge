export interface ImageTranslationResult {
  success: boolean
  extractedText: string
  sourceLanguage: string
  targetLanguage: string
  translatedText: string
  ocrConfidence: number
  processingTimeMs: number
}
