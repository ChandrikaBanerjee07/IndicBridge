export interface LatencySample {
  sourceLanguage: string
  targetLanguage: string
  textLength: number
  latencyMs: number
}

export interface PerformanceBenchmarkResult {
  samples: LatencySample[]
  averageLatencyMs: number
  minLatencyMs: number
  maxLatencyMs: number
  memoryBeforeMb: number
  memoryAfterMb: number
  memoryDeltaMb: number
  averageCpuPercent: number
  device: string
  totalTimeMs: number
}

export interface ComparisonResult {
  engine: string
  translatedText: string | null
  latencyMs: number | null
  available: boolean
  error: string | null
}

export interface TranslationComparisonResult {
  sourceLanguage: string
  targetLanguage: string
  originalText: string
  results: ComparisonResult[]
}
