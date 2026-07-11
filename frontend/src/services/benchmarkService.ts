import { apiClient } from './apiClient'
import type { PerformanceBenchmarkResult, TranslationComparisonResult } from '../types/benchmark'

interface LatencySampleDto {
  source_language: string
  target_language: string
  text_length: number
  latency_ms: number
}

interface PerformanceBenchmarkResponseDto {
  samples: LatencySampleDto[]
  average_latency_ms: number
  min_latency_ms: number
  max_latency_ms: number
  memory_before_mb: number
  memory_after_mb: number
  memory_delta_mb: number
  average_cpu_percent: number
  device: string
  total_time_ms: number
}

export async function runPerformanceBenchmark(): Promise<PerformanceBenchmarkResult> {
  const { data } = await apiClient.post<PerformanceBenchmarkResponseDto>('/benchmark/performance')

  return {
    samples: data.samples.map((sample) => ({
      sourceLanguage: sample.source_language,
      targetLanguage: sample.target_language,
      textLength: sample.text_length,
      latencyMs: sample.latency_ms,
    })),
    averageLatencyMs: data.average_latency_ms,
    minLatencyMs: data.min_latency_ms,
    maxLatencyMs: data.max_latency_ms,
    memoryBeforeMb: data.memory_before_mb,
    memoryAfterMb: data.memory_after_mb,
    memoryDeltaMb: data.memory_delta_mb,
    averageCpuPercent: data.average_cpu_percent,
    device: data.device,
    totalTimeMs: data.total_time_ms,
  }
}

interface ComparisonResultDto {
  engine: string
  translated_text: string | null
  latency_ms: number | null
  available: boolean
  error: string | null
}

interface TranslationComparisonResponseDto {
  source_language: string
  target_language: string
  original_text: string
  results: ComparisonResultDto[]
}

export async function runTranslationComparison(
  text: string,
  sourceLanguage: string,
  targetLanguage: string,
): Promise<TranslationComparisonResult> {
  const { data } = await apiClient.post<TranslationComparisonResponseDto>('/benchmark/compare', {
    text,
    source_language: sourceLanguage,
    target_language: targetLanguage,
  })

  return {
    sourceLanguage: data.source_language,
    targetLanguage: data.target_language,
    originalText: data.original_text,
    results: data.results.map((result) => ({
      engine: result.engine,
      translatedText: result.translated_text,
      latencyMs: result.latency_ms,
      available: result.available,
      error: result.error,
    })),
  }
}
