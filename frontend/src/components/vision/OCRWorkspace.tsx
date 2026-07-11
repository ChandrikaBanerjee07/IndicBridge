import { useEffect, useRef, useState } from 'react'
import type { ChangeEvent } from 'react'
import { ImageUp } from 'lucide-react'
import { Card } from '../common/Card'
import { Spinner } from '../common/Spinner'
import { LanguageSelect } from '../translation/LanguageSelect'
import { useLanguages } from '../../store/LanguagesContext'
import { useToast } from '../../store/ToastContext'
import { useSettings } from '../../store/SettingsContext'
import { getOCRSupportedLanguages, translateImage } from '../../services/visionService'
import { ApiError } from '../../services/apiClient'
import type { ImageTranslationResult } from '../../types/vision'
import { downloadTextFile } from '../../utils/download'
import { formatDuration } from '../../utils/formatters'

export function OCRWorkspace() {
  const { languages, error: languagesError } = useLanguages()
  const { settings } = useSettings()
  const { showToast } = useToast()

  const [ocrLanguages, setOcrLanguages] = useState<string[]>([])
  const [ocrLanguagesError, setOcrLanguagesError] = useState<string | null>(null)
  const [sourceLanguage, setSourceLanguage] = useState(settings.defaultSourceLanguage)
  const [targetLanguage, setTargetLanguage] = useState(settings.defaultTargetLanguage)
  const [imageFile, setImageFile] = useState<File | null>(null)
  const [imagePreviewUrl, setImagePreviewUrl] = useState<string | null>(null)
  const [isTranslating, setIsTranslating] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<ImageTranslationResult | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const imagePreviewUrlRef = useRef<string | null>(null)

  useEffect(() => {
    getOCRSupportedLanguages()
      .then(setOcrLanguages)
      .catch(() => setOcrLanguagesError('Unable to load OCR-supported languages. Please refresh the page.'))
  }, [])

  useEffect(() => {
    imagePreviewUrlRef.current = imagePreviewUrl
  }, [imagePreviewUrl])

  useEffect(() => {
    return () => {
      if (imagePreviewUrlRef.current) URL.revokeObjectURL(imagePreviewUrlRef.current)
    }
  }, [])

  useEffect(() => {
    if (ocrLanguages.length > 0 && !ocrLanguages.includes(sourceLanguage)) {
      setSourceLanguage(ocrLanguages[0])
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ocrLanguages])

  const ocrCapableLanguages = languages.filter((language) => ocrLanguages.includes(language.code))

  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0] ?? null
    setImageFile(file)
    setResult(null)
    setError(null)
    if (imagePreviewUrl) URL.revokeObjectURL(imagePreviewUrl)
    setImagePreviewUrl(file ? URL.createObjectURL(file) : null)
  }

  const handleReset = () => {
    setImageFile(null)
    setResult(null)
    setError(null)
    if (fileInputRef.current) fileInputRef.current.value = ''
    if (imagePreviewUrl) URL.revokeObjectURL(imagePreviewUrl)
    setImagePreviewUrl(null)
  }

  const handleTranslate = async () => {
    if (!imageFile || isTranslating) return
    setIsTranslating(true)
    setError(null)
    try {
      const translation = await translateImage(imageFile, sourceLanguage, targetLanguage)
      setResult(translation)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Image translation failed. Please try again.')
    } finally {
      setIsTranslating(false)
    }
  }

  const handleDownload = () => {
    if (!result) return
    downloadTextFile('image-translation.txt', `${result.extractedText}\n\n${result.translatedText}`)
    showToast('Download started', 'success')
  }

  return (
    <div className="animate-fade-in space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Image Translation</h1>
        <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
          EasyOCR extracts text from your image, then IndicTrans2 translates it.
        </p>
      </div>

      <Card>
        <div className="flex items-end gap-3">
          <LanguageSelect label="From" languages={ocrCapableLanguages} value={sourceLanguage} onChange={setSourceLanguage} />
          <LanguageSelect label="To" languages={languages} value={targetLanguage} onChange={setTargetLanguage} />
        </div>
        {ocrLanguages.length > 0 && (
          <p className="mt-1 text-xs text-gray-400">
            OCR supports: {ocrCapableLanguages.map((l) => l.displayName).join(', ')}
          </p>
        )}
        {ocrLanguagesError && <p className="mt-1 text-xs text-red-600 dark:text-red-400">{ocrLanguagesError}</p>}
        {languagesError && <p className="mt-1 text-xs text-red-600 dark:text-red-400">{languagesError}</p>}

        <div className="mt-4 flex flex-wrap items-center gap-3">
          <label className="flex cursor-pointer items-center gap-2 rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800">
            <ImageUp className="h-4 w-4" aria-hidden="true" /> Upload Image
            <input ref={fileInputRef} type="file" accept="image/*" className="hidden" onChange={handleFileChange} />
          </label>
          {imageFile && (
            <button
              type="button"
              onClick={handleReset}
              className="rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800"
            >
              Clear
            </button>
          )}
        </div>

        {imagePreviewUrl && (
          <div className="mt-4">
            <p className="mb-1 text-xs text-gray-500 dark:text-gray-400">{imageFile?.name}</p>
            <img src={imagePreviewUrl} alt="Uploaded preview" className="max-h-72 rounded-lg border border-gray-200 object-contain dark:border-gray-800" />
          </div>
        )}

        {error && <p className="mt-3 text-sm text-red-600 dark:text-red-400">{error}</p>}

        <div className="mt-4">
          <button
            type="button"
            onClick={() => void handleTranslate()}
            disabled={!imageFile || isTranslating}
            className="flex items-center gap-2 rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700 disabled:opacity-50"
          >
            {isTranslating && <Spinner />}
            Extract & Translate
          </button>
        </div>
      </Card>

      {result && (
        <Card className="space-y-4">
          <div>
            <h2 className="mb-1 text-sm font-semibold text-gray-500 dark:text-gray-400">Extracted Text (OCR)</h2>
            <p className="rounded-lg border border-gray-200 bg-gray-50 p-3 text-sm dark:border-gray-800 dark:bg-gray-900">
              {result.extractedText}
            </p>
          </div>
          <div>
            <h2 className="mb-1 text-sm font-semibold text-gray-500 dark:text-gray-400">Translated Text</h2>
            <p className="rounded-lg border border-gray-200 bg-gray-50 p-3 text-sm dark:border-gray-800 dark:bg-gray-900">
              {result.translatedText}
            </p>
          </div>
          <div className="flex items-center justify-between text-xs text-gray-400">
            <span>
              {formatDuration(result.processingTimeMs)} · OCR confidence: {(result.ocrConfidence * 100).toFixed(1)}%
            </span>
            <button
              type="button"
              onClick={handleDownload}
              className="rounded-lg border border-gray-300 px-3 py-1.5 text-xs font-medium hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800"
            >
              Download
            </button>
          </div>
        </Card>
      )}
    </div>
  )
}
