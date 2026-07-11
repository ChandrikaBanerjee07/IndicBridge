import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Card } from '../common/Card'
import { useDashboardStats } from '../../hooks/useDashboardStats'
import { useLanguages } from '../../store/LanguagesContext'
import { CHART_BAR_COLORS } from '../../utils/chartColors'

export function LanguageUsageChart() {
  const stats = useDashboardStats()
  const { languages } = useLanguages()

  const data = stats.languageUsage.map((item) => ({
    code: item.code,
    name: languages.find((lang) => lang.code === item.code)?.displayName ?? item.code,
    count: item.count,
  }))

  return (
    <Card>
      <h2 className="mb-4 text-lg font-semibold">Language Usage</h2>
      {data.length === 0 ? (
        <p className="text-sm text-gray-500 dark:text-gray-400">
          Translate something to see usage statistics here.
        </p>
      ) : (
        <ResponsiveContainer width="100%" height={240}>
          <BarChart data={data} layout="vertical" margin={{ left: 8, right: 16 }}>
            <CartesianGrid strokeDasharray="3 3" className="stroke-gray-200 dark:stroke-gray-800" horizontal={false} />
            <XAxis type="number" allowDecimals={false} tick={{ fontSize: 12 }} />
            <YAxis type="category" dataKey="name" width={80} tick={{ fontSize: 12 }} />
            <Tooltip contentStyle={{ borderRadius: 12, border: 'none', fontSize: 12 }} />
            <Bar dataKey="count" radius={[0, 8, 8, 0]}>
              {data.map((entry, index) => (
                <Cell key={entry.code} fill={CHART_BAR_COLORS[index % CHART_BAR_COLORS.length]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      )}
    </Card>
  )
}
