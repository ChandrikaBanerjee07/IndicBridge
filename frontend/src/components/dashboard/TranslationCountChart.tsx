import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Card } from '../common/Card'
import { useDashboardStats } from '../../hooks/useDashboardStats'

export function TranslationCountChart() {
  const stats = useDashboardStats()

  const data = stats.dailyCounts.map((item) => ({
    date: item.date.slice(5),
    count: item.count,
  }))

  return (
    <Card>
      <h2 className="mb-4 text-lg font-semibold">Translation Count (last 7 days)</h2>
      {data.length === 0 ? (
        <p className="text-sm text-gray-500 dark:text-gray-400">No translations yet this week.</p>
      ) : (
        <ResponsiveContainer width="100%" height={240}>
          <AreaChart data={data} margin={{ left: -16, right: 16 }}>
            <defs>
              <linearGradient id="translationCountFill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#3d5df0" stopOpacity={0.4} />
                <stop offset="100%" stopColor="#3d5df0" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" className="stroke-gray-200 dark:stroke-gray-800" vertical={false} />
            <XAxis dataKey="date" tick={{ fontSize: 12 }} />
            <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
            <Tooltip contentStyle={{ borderRadius: 12, border: 'none', fontSize: 12 }} />
            <Area type="monotone" dataKey="count" stroke="#3d5df0" strokeWidth={2} fill="url(#translationCountFill)" />
          </AreaChart>
        </ResponsiveContainer>
      )}
    </Card>
  )
}
