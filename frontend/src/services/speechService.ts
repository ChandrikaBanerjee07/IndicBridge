import { apiClient } from './apiClient'
import type { SpeechTranslationResult } from '../types/speech'

// Letting the browser compute the multipart boundary requires the instance's
// default 'Content-Type: application/json' header to be absent for this call.
const multipartHeaders = { 'Content-Type': undefined }

interface SpeechTranslationResponseDto {
  success: boolean
  transcribed_text: string
  source_language: string
  target_language: string
  translated_text: string
  whisper_detected_language: string | null
  audio_base64: string
  audio_format: string
  processing_time_ms: number
}

export async function translateSpeech(
  file: Blob,
  filename: string,
  sourceLanguage: string,
  targetLanguage: string,
): Promise<SpeechTranslationResult> {
  const formData = new FormData()
  formData.append('file', file, filename)
  formData.append('source_language', sourceLanguage)
  formData.append('target_language', targetLanguage)

  const { data } = await apiClient.post<SpeechTranslationResponseDto>('/speech/translate', formData, {
    headers: multipartHeaders,
  })

  return {
    success: data.success,
    transcribedText: data.transcribed_text,
    sourceLanguage: data.source_language,
    targetLanguage: data.target_language,
    translatedText: data.translated_text,
    whisperDetectedLanguage: data.whisper_detected_language,
    audioBase64: data.audio_base64,
    audioFormat: data.audio_format,
    processingTimeMs: data.processing_time_ms,
  }
}
