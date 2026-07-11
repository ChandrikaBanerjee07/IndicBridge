import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Card } from '../common/Card'
import type { AnalyticsSummary } from '../../types/analytics'

interface DailyActivityChartProps {
  summary: AnalyticsSummary
}

export function DailyActivityChart({ summary }: DailyActivityChartProps) {
  const data = Object.entries(summary.dailyActivity)
    .map(([date, count]) => ({ date: date.slice(5), count }))
    .sort((a, b) => a.date.localeCompare(b.date))

  return (
    <Card>
      <h2 className="mb-4 text-lg font-semibold">Daily Activity</h2>
      {data.length === 0 ? (
        <p className="text-sm text-gray-500 dark:text-gray-400">No activity recorded yet.</p>
      ) : (
        <ResponsiveContainer width="100%" height={260}>
          <AreaChart data={data} margin={{ left: -16, right: 16 }}>
            <defs>
              <linearGradient id="dailyActivityFill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#3d5df0" stopOpacity={0.4} />
                <stop offset="100%" stopColor="#3d5df0" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" className="stroke-gray-200 dark:stroke-gray-800" vertical={false} />
            <XAxis dataKey="date" tick={{ fontSize: 12 }} />
            <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
            <Tooltip contentStyle={{ borderRadius: 12, border: 'none', fontSize: 12 }} />
            <Area type="monotone" dataKey="count" stroke="#3d5df0" strokeWidth={2} fill="url(#dailyActivityFill)" />
          </AreaChart>
        </ResponsiveContainer>
      )}
    </Card>
  )
}
