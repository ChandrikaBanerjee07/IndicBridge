import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Card } from '../common/Card'
import type { AnalyticsSummary } from '../../types/analytics'
import { CHART_BAR_COLORS } from '../../utils/chartColors'

interface LanguagePairChartProps {
  summary: AnalyticsSummary
}

export function LanguagePairChart({ summary }: LanguagePairChartProps) {
  const data = Object.entries(summary.languagePairCounts)
    .map(([pair, count]) => ({ pair, count }))
    .sort((a, b) => b.count - a.count)
    .slice(0, 10)

  return (
    <Card>
      <h2 className="mb-4 text-lg font-semibold">Language Pair Usage</h2>
      {data.length === 0 ? (
        <p className="text-sm text-gray-500 dark:text-gray-400">No translations recorded yet.</p>
      ) : (
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={data} layout="vertical" margin={{ left: 8, right: 16 }}>
            <CartesianGrid strokeDasharray="3 3" className="stroke-gray-200 dark:stroke-gray-800" horizontal={false} />
            <XAxis type="number" allowDecimals={false} tick={{ fontSize: 12 }} />
            <YAxis type="category" dataKey="pair" width={70} tick={{ fontSize: 12 }} />
            <Tooltip contentStyle={{ borderRadius: 12, border: 'none', fontSize: 12 }} />
            <Bar dataKey="count" radius={[0, 8, 8, 0]}>
              {data.map((entry, index) => (
                <Cell key={entry.pair} fill={CHART_BAR_COLORS[index % CHART_BAR_COLORS.length]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      )}
    </Card>
  )
}
