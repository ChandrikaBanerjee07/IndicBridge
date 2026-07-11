import { apiClient } from './apiClient'
import type { ImageTranslationResult } from '../types/vision'

const multipartHeaders = { 'Content-Type': undefined }

export async function getOCRSupportedLanguages(): Promise<string[]> {
  const { data } = await apiClient.get<string[]>('/vision/supported-languages')
  return data
}

interface ImageTranslationResponseDto {
  success: boolean
  extracted_text: string
  source_language: string
  target_language: string
  translated_text: string
  ocr_confidence: number
  processing_time_ms: number
}

export async function translateImage(
  file: File,
  sourceLanguage: string,
  targetLanguage: string,
): Promise<ImageTranslationResult> {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('source_language', sourceLanguage)
  formData.append('target_language', targetLanguage)

  const { data } = await apiClient.post<ImageTranslationResponseDto>('/vision/translate-image', formData, {
    headers: multipartHeaders,
  })

  return {
    success: data.success,
    extractedText: data.extracted_text,
    sourceLanguage: data.source_language,
    targetLanguage: data.target_language,
    translatedText: data.translated_text,
    ocrConfidence: data.ocr_confidence,
    processingTimeMs: data.processing_time_ms,
  }
}
