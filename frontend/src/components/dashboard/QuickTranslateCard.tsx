import { useNavigate } from 'react-router-dom'
import { useState } from 'react'
import { ArrowRight } from 'lucide-react'
import { Card } from '../common/Card'

export function QuickTranslateCard() {
  const [text, setText] = useState('')
  const navigate = useNavigate()

  const handleSubmit = (event: React.FormEvent) => {
    event.preventDefault()
    navigate('/translate', { state: { prefillText: text } })
  }

  return (
    <Card>
      <h2 className="mb-2 text-lg font-semibold">Quick Translate</h2>
      <p className="mb-4 text-sm text-gray-500 dark:text-gray-400">
        Type something and jump straight into the full translator.
      </p>
      <form onSubmit={handleSubmit} className="flex flex-col gap-3 sm:flex-row">
        <input
          type="text"
          value={text}
          onChange={(event) => setText(event.target.value)}
          placeholder="Type text to translate..."
          aria-label="Text to translate"
          className="flex-1 rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm dark:border-gray-700 dark:bg-gray-800"
        />
        <button
          type="submit"
          className="flex items-center justify-center gap-1.5 rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700"
        >
          Translate
          <ArrowRight className="h-4 w-4" aria-hidden="true" />
        </button>
      </form>
    </Card>
  )
}
