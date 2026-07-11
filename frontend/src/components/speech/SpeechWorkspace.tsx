import { useEffect, useRef, useState } from 'react'
import type { ChangeEvent } from 'react'
import { Mic, Square, Upload } from 'lucide-react'
import { Card } from '../common/Card'
import { Spinner } from '../common/Spinner'
import { LanguageSelect } from '../translation/LanguageSelect'
import { useLanguages } from '../../store/LanguagesContext'
import { useAudioRecorder } from '../../hooks/useAudioRecorder'
import { useSettings } from '../../store/SettingsContext'
import { useToast } from '../../store/ToastContext'
import { translateSpeech } from '../../services/speechService'
import { ApiError } from '../../services/apiClient'
import type { SpeechTranslationResult } from '../../types/speech'
import { base64ToBlobUrl } from '../../utils/audio'
import { formatDuration } from '../../utils/formatters'

export function SpeechWorkspace() {
  const { languages, error: languagesError } = useLanguages()
  const { settings } = useSettings()
  const { showToast } = useToast()
  const recorder = useAudioRecorder()

  const [sourceLanguage, setSourceLanguage] = useState(settings.defaultSourceLanguage)
  const [targetLanguage, setTargetLanguage] = useState(settings.defaultTargetLanguage)
  const [uploadedFile, setUploadedFile] = useState<File | null>(null)
  const [isTranslating, setIsTranslating] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<SpeechTranslationResult | null>(null)
  const [outputAudioUrl, setOutputAudioUrl] = useState<string | null>(null)

  const inputAudioUrlRef = useRef<string | null>(null)
  const [inputAudioUrl, setInputAudioUrl] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const outputAudioUrlRef = useRef<string | null>(null)

  const activeAudio: { blob: Blob; filename: string } | null = recorder.recordedBlob
    ? { blob: recorder.recordedBlob, filename: 'recording.webm' }
    : uploadedFile
      ? { blob: uploadedFile, filename: uploadedFile.name }
      : null

  useEffect(() => {
    if (inputAudioUrlRef.current) {
      URL.revokeObjectURL(inputAudioUrlRef.current)
      inputAudioUrlRef.current = null
    }
    if (activeAudio) {
      const url = URL.createObjectURL(activeAudio.blob)
      inputAudioUrlRef.current = url
      setInputAudioUrl(url)
    } else {
      setInputAudioUrl(null)
    }
    return () => {
      if (inputAudioUrlRef.current) URL.revokeObjectURL(inputAudioUrlRef.current)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [recorder.recordedBlob, uploadedFile])

  useEffect(() => {
    outputAudioUrlRef.current = outputAudioUrl
  }, [outputAudioUrl])

  useEffect(() => {
    return () => {
      if (outputAudioUrlRef.current) URL.revokeObjectURL(outputAudioUrlRef.current)
    }
  }, [])

  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0] ?? null
    recorder.reset()
    setUploadedFile(file)
    setResult(null)
    setError(null)
  }

  const handleUseMicrophone = async () => {
    setUploadedFile(null)
    if (fileInputRef.current) fileInputRef.current.value = ''
    setResult(null)
    setError(null)
    await recorder.startRecording()
  }

  const handleReset = () => {
    recorder.reset()
    setUploadedFile(null)
    if (fileInputRef.current) fileInputRef.current.value = ''
    setResult(null)
    setError(null)
    if (outputAudioUrl) URL.revokeObjectURL(outputAudioUrl)
    setOutputAudioUrl(null)
  }

  const handleTranslate = async () => {
    if (!activeAudio || isTranslating) return
    setIsTranslating(true)
    setError(null)
    try {
      const translation = await translateSpeech(activeAudio.blob, activeAudio.filename, sourceLanguage, targetLanguage)
      setResult(translation)
      if (outputAudioUrl) URL.revokeObjectURL(outputAudioUrl)
      setOutputAudioUrl(base64ToBlobUrl(translation.audioBase64, `audio/${translation.audioFormat}`))
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Speech translation failed. Please try again.')
    } finally {
      setIsTranslating(false)
    }
  }

  const handleDownload = () => {
    if (!outputAudioUrl || !result) return
    const link = document.createElement('a')
    link.href = outputAudioUrl
    link.download = `translation.${result.audioFormat}`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    showToast('Download started', 'success')
  }

  return (
    <div className="animate-fade-in space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Speech Translation</h1>
        <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
          Whisper transcribes your speech, IndicTrans2 translates it, and MMS-TTS speaks the result aloud.
        </p>
      </div>

      <Card>
        <div className="flex items-end gap-3">
          <LanguageSelect
            label="From"
            languages={languages}
            value={sourceLanguage}
            onChange={setSourceLanguage}
            allowAutoDetect
          />
          <LanguageSelect label="To" languages={languages} value={targetLanguage} onChange={setTargetLanguage} />
        </div>
        {languagesError && <p className="mt-1 text-xs text-red-600 dark:text-red-400">{languagesError}</p>}

        <div className="mt-4 flex flex-wrap items-center gap-3">
          <button
            type="button"
            onClick={() => void (recorder.isRecording ? recorder.stopRecording() : handleUseMicrophone())}
            className={`flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium text-white ${
              recorder.isRecording ? 'bg-red-600 hover:bg-red-700' : 'bg-brand-600 hover:bg-brand-700'
            }`}
          >
            {recorder.isRecording ? (
              <>
                <Square className="h-4 w-4" aria-hidden="true" /> Stop Recording
              </>
            ) : (
              <>
                <Mic className="h-4 w-4" aria-hidden="true" /> Record
              </>
            )}
          </button>

          <label className="flex cursor-pointer items-center gap-2 rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800">
            <Upload className="h-4 w-4" aria-hidden="true" /> Upload Audio
            <input
              ref={fileInputRef}
              type="file"
              accept="audio/*"
              className="hidden"
              onChange={handleFileChange}
            />
          </label>

          {activeAudio && (
            <button
              type="button"
              onClick={handleReset}
              className="rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800"
            >
              Clear
            </button>
          )}
        </div>

        {recorder.error && <p className="mt-2 text-sm text-red-600 dark:text-red-400">{recorder.error}</p>}

        {inputAudioUrl && (
          <div className="mt-4">
            <p className="mb-1 text-xs text-gray-500 dark:text-gray-400">
              {recorder.recordedBlob ? 'Recorded audio' : `Uploaded: ${uploadedFile?.name}`}
            </p>
            <audio controls src={inputAudioUrl} className="w-full" />
          </div>
        )}

        {error && <p className="mt-3 text-sm text-red-600 dark:text-red-400">{error}</p>}

        <div className="mt-4">
          <button
            type="button"
            onClick={() => void handleTranslate()}
            disabled={!activeAudio || isTranslating}
            className="flex items-center gap-2 rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700 disabled:opacity-50"
          >
            {isTranslating && <Spinner />}
            Translate Speech
          </button>
        </div>
      </Card>

      {result && (
        <Card className="space-y-4">
          <div>
            <h2 className="mb-1 text-sm font-semibold text-gray-500 dark:text-gray-400">Transcribed Text</h2>
            <p className="rounded-lg border border-gray-200 bg-gray-50 p-3 text-sm dark:border-gray-800 dark:bg-gray-900">
              {result.transcribedText}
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
              {formatDuration(result.processingTimeMs)}
              {result.whisperDetectedLanguage ? ` · Whisper detected: ${result.whisperDetectedLanguage.toUpperCase()}` : ''}
            </span>
          </div>
          {outputAudioUrl && (
            <div>
              <h2 className="mb-1 text-sm font-semibold text-gray-500 dark:text-gray-400">Speech Output</h2>
              <audio controls src={outputAudioUrl} className="w-full" />
              <button
                type="button"
                onClick={handleDownload}
                className="mt-2 rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800"
              >
                Download Audio
              </button>
            </div>
          )}
        </Card>
      )}
    </div>
  )
}
