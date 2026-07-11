import { apiClient } from './apiClient'
import type { DocumentTranslationResult } from '../types/document'

const multipartHeaders = { 'Content-Type': undefined }

interface DocumentTranslationResponseDto {
  success: boolean
  source_language: string
  target_language: string
  original_filename: string
  output_format: string
  paragraph_count: number
  character_count: number
  processing_time_ms: number
  document_base64: string
}

export async function translateDocument(
  file: File,
  sourceLanguage: string,
  targetLanguage: string,
): Promise<DocumentTranslationResult> {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('source_language', sourceLanguage)
  formData.append('target_language', targetLanguage)

  const { data } = await apiClient.post<DocumentTranslationResponseDto>('/documents/translate', formData, {
    headers: multipartHeaders,
  })

  return {
    success: data.success,
    sourceLanguage: data.source_language,
    targetLanguage: data.target_language,
    originalFilename: data.original_filename,
    outputFormat: data.output_format,
    paragraphCount: data.paragraph_count,
    characterCount: data.character_count,
    processingTimeMs: data.processing_time_ms,
    documentBase64: data.document_base64,
  }
}
