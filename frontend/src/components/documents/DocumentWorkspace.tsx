import { useRef, useState } from 'react'
import type { ChangeEvent } from 'react'
import { Upload } from 'lucide-react'
import { Card } from '../common/Card'
import { Spinner } from '../common/Spinner'
import { LanguageSelect } from '../translation/LanguageSelect'
import { useLanguages } from '../../store/LanguagesContext'
import { useSettings } from '../../store/SettingsContext'
import { useToast } from '../../store/ToastContext'
import { translateDocument } from '../../services/documentService'
import { ApiError } from '../../services/apiClient'
import type { DocumentTranslationResult } from '../../types/document'
import { downloadBase64File } from '../../utils/download'
import { formatDuration } from '../../utils/formatters'

const MIME_TYPES: Record<string, string> = {
  pdf: 'application/pdf',
  docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  txt: 'text/plain',
}

export function DocumentWorkspace() {
  const { languages, error: languagesError } = useLanguages()
  const { settings } = useSettings()
  const { showToast } = useToast()

  const [sourceLanguage, setSourceLanguage] = useState(settings.defaultSourceLanguage)
  const [targetLanguage, setTargetLanguage] = useState(settings.defaultTargetLanguage)
  const [file, setFile] = useState<File | null>(null)
  const [isTranslating, setIsTranslating] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<DocumentTranslationResult | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    setFile(event.target.files?.[0] ?? null)
    setResult(null)
    setError(null)
  }

  const handleReset = () => {
    setFile(null)
    setResult(null)
    setError(null)
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  const handleTranslate = async () => {
    if (!file || isTranslating) return
    setIsTranslating(true)
    setError(null)
    try {
      const translation = await translateDocument(file, sourceLanguage, targetLanguage)
      setResult(translation)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Document translation failed. Please try again.')
    } finally {
      setIsTranslating(false)
    }
  }

  const handleDownload = () => {
    if (!result) return
    const mimeType = MIME_TYPES[result.outputFormat] ?? 'application/octet-stream'
    const baseName = result.originalFilename.replace(/\.[^.]+$/, '')
    downloadBase64File(`${baseName}-translated.${result.outputFormat}`, result.documentBase64, mimeType)
    showToast('Download started', 'success')
  }

  return (
    <div className="animate-fade-in space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Document Translation</h1>
        <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
          Upload a PDF, DOCX, or TXT file and get a translated document back with formatting preserved.
        </p>
      </div>

      <Card>
        <div className="flex items-end gap-3">
          <LanguageSelect label="From" languages={languages} value={sourceLanguage} onChange={setSourceLanguage} />
          <LanguageSelect label="To" languages={languages} value={targetLanguage} onChange={setTargetLanguage} />
        </div>
        {languagesError && <p className="mt-1 text-xs text-red-600 dark:text-red-400">{languagesError}</p>}

        <div className="mt-4 flex flex-wrap items-center gap-3">
          <label className="flex cursor-pointer items-center gap-2 rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800">
            <Upload className="h-4 w-4" aria-hidden="true" /> Upload Document
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx,.txt"
              className="hidden"
              onChange={handleFileChange}
            />
          </label>
          {file && (
            <button
              type="button"
              onClick={handleReset}
              className="rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800"
            >
              Clear
            </button>
          )}
        </div>

        {file && <p className="mt-2 text-xs text-gray-500 dark:text-gray-400">{file.name}</p>}
        {error && <p className="mt-3 text-sm text-red-600 dark:text-red-400">{error}</p>}

        <div className="mt-4">
          <button
            type="button"
            onClick={() => void handleTranslate()}
            disabled={!file || isTranslating}
            className="flex items-center gap-2 rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700 disabled:opacity-50"
          >
            {isTranslating && <Spinner />}
            Translate Document
          </button>
        </div>
      </Card>

      {result && (
        <Card className="space-y-4">
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-500 dark:text-gray-400">
              {result.paragraphCount} paragraphs · {result.characterCount} characters ·{' '}
              {formatDuration(result.processingTimeMs)}
            </span>
            <button
              type="button"
              onClick={handleDownload}
              className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700"
            >
              Download Translated {result.outputFormat.toUpperCase()}
            </button>
          </div>
        </Card>
      )}
    </div>
  )
}
