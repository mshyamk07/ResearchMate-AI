import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import {
  BarChart,
  Bar,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from 'recharts'
import { BarChart3, LineChart as LineChartIcon } from 'lucide-react'
import { fetchAnalytics } from '../lib/api'

const chartColors = ['#6366F1', '#0EA5E9', '#22C55E', '#F59E0B', '#EF4444']

export default function AnalyticsPage() {
  const [analytics, setAnalytics] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    async function loadAnalytics() {
      try {
        const data = await fetchAnalytics()
        setAnalytics(data)
      } catch (err) {
        console.error(err)
        setError('Unable to load analytics data.')
      } finally {
        setLoading(false)
      }
    }
    loadAnalytics()
  }, [])

  const yearsData = analytics
    ? Object.entries(analytics.years || {}).map(([year, count]) => ({ year, count })).sort((a, b) => (a.year > b.year ? 1 : -1))
    : []

  const publisherData = analytics
    ? Object.entries(analytics.publishers || {})
        .map(([name, value]) => ({ name, value }))
        .sort((a, b) => b.value - a.value)
        .slice(0, 5)
    : []

  const metrics = analytics
    ? [
        { label: 'Total Papers', value: analytics.total_papers || 0 },
        { label: 'Total Chunks', value: analytics.total_chunks || 0 },
        { label: 'Avg pages', value: analytics.average_pages || 0 },
        { label: 'Avg chunks', value: analytics.average_chunks || 0 },
      ]
    : []

  return (
    <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }} className="space-y-8">
      <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Analytics</p>
            <h2 className="text-3xl font-semibold text-slate-950 dark:text-white">Performance and usage metrics.</h2>
          </div>
          <button onClick={() => window.location.reload()} className="inline-flex items-center gap-2 rounded-3xl bg-gradient-to-r from-primary to-secondary px-5 py-3 text-sm font-semibold text-white shadow-soft transition hover:-translate-y-1">
            <BarChart3 className="h-4 w-4" /> Refresh data
          </button>
        </div>
      </div>

      {loading ? (
        <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 text-center shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
          Loading analytics...
        </div>
      ) : error ? (
        <div className="glass-card rounded-[2rem] border border-rose-200 bg-rose-50 p-8 text-center text-rose-700 shadow-glass dark:border-rose-400/40 dark:bg-rose-900/20 dark:text-rose-200">
          {error}
        </div>
      ) : (
        <>
          <div className="grid gap-6 lg:grid-cols-2 xl:grid-cols-4">
            {metrics.map((metric) => (
              <div key={metric.label} className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-6 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
                <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">{metric.label}</p>
                <p className="mt-4 text-3xl font-semibold text-slate-950 dark:text-white">{metric.value}</p>
              </div>
            ))}
          </div>

          <div className="grid gap-6 lg:grid-cols-[1fr_0.8fr]">
            <section className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
              <div className="flex items-center justify-between gap-4">
                <div>
                  <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Trend</p>
                  <h3 className="mt-3 text-2xl font-semibold text-slate-950 dark:text-white">Publications by year</h3>
                </div>
              </div>
              <div className="mt-8 h-[320px]">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={yearsData} margin={{ top: 16, right: 16, left: 0, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                    <XAxis dataKey="year" tickLine={false} axisLine={false} />
                    <YAxis tickLine={false} axisLine={false} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#6366F1" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>

            <section className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
              <div className="flex items-center justify-between gap-4">
                <div>
                  <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Distribution</p>
                  <h3 className="mt-3 text-2xl font-semibold text-slate-950 dark:text-white">Top publishers</h3>
                </div>
                <div className="inline-flex items-center gap-2 rounded-full bg-slate-100 px-3 py-2 text-sm font-semibold text-slate-700 dark:bg-slate-900 dark:text-slate-200">
                  <LineChartIcon className="h-4 w-4" /> Breakdown
                </div>
              </div>
              <div className="mt-8 h-[320px]">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={publisherData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={110} innerRadius={48} paddingAngle={4}>
                      {publisherData.map((entry, index) => (
                        <Cell key={entry.name} fill={chartColors[index % chartColors.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                    <Legend verticalAlign="bottom" height={36} />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </section>
          </div>
        </>
      )}
    </motion.div>
  )
}
