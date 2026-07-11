import { ArrowLeftRight } from 'lucide-react'

interface SwapLanguagesButtonProps {
  onSwap: () => void
}

export function SwapLanguagesButton({ onSwap }: SwapLanguagesButtonProps) {
  return (
    <button
      type="button"
      onClick={onSwap}
      aria-label="Swap source and target languages"
      title="Swap languages"
      className="mt-5 flex h-9 w-9 shrink-0 items-center justify-center self-start rounded-full border border-gray-300 text-gray-500 hover:bg-gray-100 dark:border-gray-700 dark:text-gray-400 dark:hover:bg-gray-800"
    >
      <ArrowLeftRight className="h-4 w-4" aria-hidden="true" />
    </button>
  )
}
