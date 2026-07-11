export interface HistoryEntry {
  id: string
  sourceLanguage: string
  targetLanguage: string
  sourceText: string
  translatedText: string
  detectedLanguage: string | null
  /** Language-identification confidence (0-1) for this text; the closest
   *  real, non-fabricated proxy we have for "translation accuracy" since we
   *  have no reference translations to score against. */
  detectionConfidence: number | null
  createdAt: string
  favorite: boolean
}

export type HistorySortKey = 'newest' | 'oldest' | 'source-az' | 'target-az'
