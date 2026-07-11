interface LoadingSkeletonProps {
  className?: string
}

export function LoadingSkeleton({ className = 'h-4 w-full' }: LoadingSkeletonProps) {
  return <div className={`animate-pulse rounded-md bg-gray-200 dark:bg-gray-800 ${className}`} />
}
