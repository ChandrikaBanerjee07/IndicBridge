import { useState } from 'react'
import { Card } from '../common/Card'
import { Spinner } from '../common/Spinner'
import { StatCard } from '../common/StatCard'
import { LanguageSelect } from '../translation/LanguageSelect'
import { PerformanceChart } from './PerformanceChart'
import { useLanguages } from '../../store/LanguagesContext'
import { useSettings } from '../../store/SettingsContext'
import { runPerformanceBenchmark, runTranslationComparison } from '../../services/benchmarkService'
import { ApiError } from '../../services/apiClient'
import type { PerformanceBenchmarkResult, TranslationComparisonResult } from '../../types/benchmark'

export function BenchmarkWorkspace() {
  const { languages, error: languagesError } = useLanguages()
  const { settings } = useSettings()

  const [performanceResult, setPerformanceResult] = useState<PerformanceBenchmarkResult | null>(null)
  const [isRunningPerformance, setIsRunningPerformance] = useState(false)
  const [performanceError, setPerformanceError] = useState<string | null>(null)

  const [sourceLanguage, setSourceLanguage] = useState(settings.defaultSourceLanguage)
  const [targetLanguage, setTargetLanguage] = useState(settings.defaultTargetLanguage)
  const [comparisonText, setComparisonText] = useState('The weather is beautiful today.')
  const [comparisonResult, setComparisonResult] = useState<TranslationComparisonResult | null>(null)
  const [isRunningComparison, setIsRunningComparison] = useState(false)
  const [comparisonError, setComparisonError] = useState<string | null>(null)

  const handleRunPerformance = async () => {
    if (isRunningPerformance) return
    setIsRunningPerformance(true)
    setPerformanceError(null)
    try {
      const result = await runPerformanceBenchmark()
      setPerformanceResult(result)
    } catch (err) {
      setPerformanceError(err instanceof ApiError ? err.message : 'Performance benchmark failed.')
    } finally {
      setIsRunningPerformance(false)
    }
  }

  const handleRunComparison = async () => {
    if (!comparisonText.trim() || isRunningComparison) return
    setIsRunningComparison(true)
    setComparisonError(null)
    try {
      const result = await runTranslationComparison(comparisonText, sourceLanguage, targetLanguage)
      setComparisonResult(result)
    } catch (err) {
      setComparisonError(err instanceof ApiError ? err.message : 'Model comparison failed.')
    } finally {
      setIsRunningComparison(false)
    }
  }

  return (
    <div className="animate-fade-in space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Model Benchmark</h1>
        <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
          Measure real inference performance and compare IndicTrans2 against Google Translate.
        </p>
      </div>

      <Card>
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold">Performance Benchmark</h2>
          <button
            type="button"
            onClick={() => void handleRunPerformance()}
            disabled={isRunningPerformance}
            className="flex items-center gap-2 rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700 disabled:opacity-50"
          >
            {isRunningPerformance && <Spinner />}
            Run Benchmark
          </button>
        </div>

        {performanceError && <p className="mt-3 text-sm text-red-600 dark:text-red-400">{performanceError}</p>}

        {performanceResult && (
          <div className="mt-4 space-y-4">
            <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
              <StatCard label="Avg Latency" value={`${performanceResult.averageLatencyMs.toFixed(0)} ms`} />
              <StatCard
                label="Min / Max Latency"
                value={`${performanceResult.minLatencyMs.toFixed(0)} / ${performanceResult.maxLatencyMs.toFixed(0)} ms`}
              />
              <StatCard label="Memory Delta" value={`${performanceResult.memoryDeltaMb.toFixed(1)} MB`} />
              <StatCard label="Avg CPU" value={`${performanceResult.averageCpuPercent.toFixed(1)}%`} hint={`Device: ${performanceResult.device}`} />
            </div>
            <PerformanceChart result={performanceResult} />
          </div>
        )}
      </Card>

      <Card>
        <h2 className="text-lg font-semibold">IndicTrans2 vs Google Translate</h2>
        <div className="mt-4 flex items-end gap-3">
          <LanguageSelect label="From" languages={languages} value={sourceLanguage} onChange={setSourceLanguage} />
          <LanguageSelect label="To" languages={languages} value={targetLanguage} onChange={setTargetLanguage} />
        </div>
        {languagesError && <p className="mt-1 text-xs text-red-600 dark:text-red-400">{languagesError}</p>}
        <textarea
          className="mt-4 h-24 w-full resize-none rounded-lg border border-gray-300 bg-white p-3 text-sm dark:border-gray-700 dark:bg-gray-800"
          value={comparisonText}
          onChange={(event) => setComparisonText(event.target.value)}
          placeholder="Enter text to compare across engines..."
          aria-label="Text to compare across engines"
        />

        {comparisonError && <p className="mt-3 text-sm text-red-600 dark:text-red-400">{comparisonError}</p>}

        <div className="mt-3">
          <button
            type="button"
            onClick={() => void handleRunComparison()}
            disabled={!comparisonText.trim() || isRunningComparison}
            className="flex items-center gap-2 rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700 disabled:opacity-50"
          >
            {isRunningComparison && <Spinner />}
            Compare Engines
          </button>
        </div>

        {comparisonResult && (
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            {comparisonResult.results.map((result) => (
              <div
                key={result.engine}
                className="rounded-lg border border-gray-200 bg-gray-50 p-3 text-sm dark:border-gray-800 dark:bg-gray-900"
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold">{result.engine}</span>
                  {result.available ? (
                    <span className="text-xs text-green-600 dark:text-green-400">
                      {result.latencyMs?.toFixed(0)} ms
                    </span>
                  ) : (
                    <span className="text-xs text-gray-400">Unavailable</span>
                  )}
                </div>
                <p className="mt-2">
                  {result.available ? result.translatedText : <span className="text-gray-400">{result.error}</span>}
                </p>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  )
}
