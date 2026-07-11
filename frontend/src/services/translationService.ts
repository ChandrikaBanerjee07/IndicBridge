import { apiClient } from './apiClient'
import type {
  LanguageDetectionResult,
  TranslationAnalysisResult,
  TranslationResult,
} from '../types/translation'

interface TranslateResponseDto {
  success: boolean
  source_language: string
  target_language: string
  original_text: string
  translated_text: string
  model: string
  translation_direction: string
  processing_time_ms: number
  cache_hit: boolean
  timestamp: string
  detected_language: string | null
}

export async function translateText(
  sourceLanguage: string,
  targetLanguage: string,
  text: string,
): Promise<TranslationResult> {
  const { data } = await apiClient.post<TranslateResponseDto>('/translate', {
    source_language: sourceLanguage,
    target_language: targetLanguage,
    text,
  })

  return {
    success: data.success,
    sourceLanguage: data.source_language,
    targetLanguage: data.target_language,
    originalText: data.original_text,
    translatedText: data.translated_text,
    model: data.model,
    translationDirection: data.translation_direction,
    processingTimeMs: data.processing_time_ms,
    cacheHit: data.cache_hit,
    timestamp: data.timestamp,
    detectedLanguage: data.detected_language,
  }
}

interface DetectResponseDto {
  detected_language: string
  confidence: number
}

export async function detectLanguage(text: string): Promise<LanguageDetectionResult> {
  const { data } = await apiClient.post<DetectResponseDto>('/detect-language', { text })
  return { detectedLanguage: data.detected_language, confidence: data.confidence }
}

interface TranslationAnalysisResponseDto {
  success: boolean
  source_language: string
  target_language: string
  translated_text: string
  alternatives: string[]
  confidence: number
  back_translation: string
  similarity_score: number
}

export async function analyzeTranslation(
  sourceLanguage: string,
  targetLanguage: string,
  text: string,
  numAlternatives = 3,
): Promise<TranslationAnalysisResult> {
  const { data } = await apiClient.post<TranslationAnalysisResponseDto>('/translate/analyze', {
    source_language: sourceLanguage,
    target_language: targetLanguage,
    text,
    num_alternatives: numAlternatives,
  })

  return {
    success: data.success,
    sourceLanguage: data.source_language,
    targetLanguage: data.target_language,
    translatedText: data.translated_text,
    alternatives: data.alternatives,
    confidence: data.confidence,
    backTranslation: data.back_translation,
    similarityScore: data.similarity_score,
  }
}
