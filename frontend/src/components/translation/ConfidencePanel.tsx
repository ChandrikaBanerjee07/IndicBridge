import { Spinner } from '../common/Spinner'
import { useTranslationAnalysis } from '../../hooks/useTranslationAnalysis'

interface ConfidencePanelProps {
  sourceLanguage: string
  targetLanguage: string
  text: string
}

export function ConfidencePanel({ sourceLanguage, targetLanguage, text }: ConfidencePanelProps) {
  const { analysis, isAnalyzing, error, analyze, clear } = useTranslationAnalysis()

  const handleAnalyze = () => {
    void analyze(sourceLanguage, targetLanguage, text)
  }

  if (!analysis && !isAnalyzing && !error) {
    return (
      <button
        type="button"
        onClick={handleAnalyze}
        className="text-xs font-medium text-brand-600 hover:underline dark:text-brand-100"
      >
        Show confidence &amp; alternatives
      </button>
    )
  }

  return (
    <div className="mt-3 rounded-lg border border-gray-200 bg-gray-50 p-3 text-sm dark:border-gray-800 dark:bg-gray-900">
      {isAnalyzing && (
        <div className="flex items-center gap-2 text-gray-500 dark:text-gray-400">
          <Spinner /> Analyzing confidence, alternatives, and similarity…
        </div>
      )}

      {error && (
        <div>
          <p className="text-red-600 dark:text-red-400">{error}</p>
          <button type="button" onClick={clear} className="mt-2 text-xs text-brand-600 hover:underline dark:text-brand-100">
            Dismiss
          </button>
        </div>
      )}

      {analysis && (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="font-semibold">Confidence Score</span>
            <span>{(analysis.confidence * 100).toFixed(1)}%</span>
          </div>
          <div className="h-1.5 w-full overflow-hidden rounded-full bg-gray-200 dark:bg-gray-800">
            <div className="h-full rounded-full bg-brand-600" style={{ width: `${analysis.confidence * 100}%` }} />
          </div>
          <p className="text-xs text-gray-400">Model's own beam-search confidence — not a correctness guarantee.</p>

          {analysis.alternatives.length > 0 && (
            <div>
              <p className="font-semibold">Alternative Phrasings</p>
              <p className="mb-1 text-xs text-gray-400">
                Next-best candidates from beam search — not guaranteed formal/informal variants.
              </p>
              <ul className="list-inside list-disc space-y-1">
                {analysis.alternatives.map((alt, index) => (
                  <li key={index}>{alt}</li>
                ))}
              </ul>
            </div>
          )}

          <div>
            <p className="font-semibold">Semantic Similarity</p>
            <p className="text-xs text-gray-400">
              Back-translated to {analysis.sourceLanguage.toUpperCase()}: "{analysis.backTranslation}"
            </p>
            <div className="mt-1 flex items-center justify-between">
              <div className="h-1.5 w-full max-w-[200px] overflow-hidden rounded-full bg-gray-200 dark:bg-gray-800">
                <div
                  className="h-full rounded-full bg-emerald-500"
                  style={{ width: `${analysis.similarityScore * 100}%` }}
                />
              </div>
              <span className="ml-2">{(analysis.similarityScore * 100).toFixed(1)}%</span>
            </div>
            <p className="mt-1 text-xs text-gray-400">
              Lexical similarity between the original text and its back-translation, not a semantic embedding score.
            </p>
          </div>

          <button type="button" onClick={clear} className="text-xs text-brand-600 hover:underline dark:text-brand-100">
            Hide
          </button>
        </div>
      )}
    </div>
  )
}
