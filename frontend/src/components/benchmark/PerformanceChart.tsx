import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import type { PerformanceBenchmarkResult } from '../../types/benchmark'

interface PerformanceChartProps {
  result: PerformanceBenchmarkResult
}

export function PerformanceChart({ result }: PerformanceChartProps) {
  const data = result.samples.map((sample) => ({
    pair: `${sample.sourceLanguage}→${sample.targetLanguage}`,
    latencyMs: sample.latencyMs,
  }))

  return (
    <ResponsiveContainer width="100%" height={240}>
      <BarChart data={data} margin={{ left: -16, right: 16 }}>
        <CartesianGrid strokeDasharray="3 3" className="stroke-gray-200 dark:stroke-gray-800" vertical={false} />
        <XAxis dataKey="pair" tick={{ fontSize: 12 }} />
        <YAxis tick={{ fontSize: 12 }} />
        <Tooltip contentStyle={{ borderRadius: 12, border: 'none', fontSize: 12 }} />
        <Bar dataKey="latencyMs" fill="#3d5df0" radius={[8, 8, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  )
}
