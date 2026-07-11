export interface SpeechTranslationResult {
  success: boolean
  transcribedText: string
  sourceLanguage: string
  targetLanguage: string
  translatedText: string
  whisperDetectedLanguage: string | null
  audioBase64: string
  audioFormat: string
  processingTimeMs: number
}
