export interface DocumentTranslationResult {
  success: boolean
  sourceLanguage: string
  targetLanguage: string
  originalFilename: string
  outputFormat: string
  paragraphCount: number
  characterCount: number
  processingTimeMs: number
  documentBase64: string
}
