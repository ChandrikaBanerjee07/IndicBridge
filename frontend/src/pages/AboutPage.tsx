import { Brain, Compass, Flame, Leaf, Palette, Radio, Server, SquareCode } from 'lucide-react'
import { Card } from '../components/common/Card'

const TECH_STACK = [
  { label: 'React 19 + TypeScript', icon: SquareCode },
  { label: 'Tailwind CSS v4', icon: Palette },
  { label: 'React Router', icon: Compass },
  { label: 'Axios', icon: Radio },
  { label: 'FastAPI (Python)', icon: Server },
  { label: 'IndicTrans2 (AI4Bharat)', icon: Brain },
  { label: 'PyTorch + Transformers', icon: Flame },
  { label: 'MongoDB', icon: Leaf },
]

export function AboutPage() {
  return (
    <div className="animate-fade-in space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">About IndicBridge</h1>
        <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
          An AI-powered translation platform for Indian regional languages.
        </p>
      </div>

      <Card>
        <h2 className="mb-2 text-lg font-semibold">What it does</h2>
        <p className="text-sm text-gray-600 dark:text-gray-400">
          IndicBridge translates between English and 10 Indian languages — Hindi, Tamil, Telugu, Kannada,
          Malayalam, Bengali, Marathi, Gujarati, Punjabi, and Odia — using AI4Bharat's IndicTrans2 neural machine
          translation models, running locally on the backend.
        </p>
      </Card>

      <Card>
        <h2 className="mb-2 text-lg font-semibold">Technology</h2>
        <ul className="grid grid-cols-1 gap-2 text-sm text-gray-600 sm:grid-cols-2 dark:text-gray-400">
          {TECH_STACK.map(({ label, icon: Icon }) => (
            <li key={label} className="flex items-center gap-2">
              <Icon className="h-4 w-4 shrink-0 text-brand-600 dark:text-brand-100" aria-hidden="true" />
              {label}
            </li>
          ))}
        </ul>
      </Card>

      <Card>
        <h2 className="mb-2 text-lg font-semibold">Privacy</h2>
        <p className="text-sm text-gray-600 dark:text-gray-400">
          Translation history and preferences are stored only in this browser's local storage — nothing is sent
          to a server beyond the text you actively choose to translate.
        </p>
      </Card>
    </div>
  )
}
