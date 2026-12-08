import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { ChartBar, FileText, MessageCircle, UploadCloud } from 'lucide-react'
import { StatCard } from '../components/ui/StatCard'
import { RecentTable } from '../components/ui/RecentTable'
import { fetchPapers, fetchAnalytics } from '../lib/api'

const staticStats = [
  { label: 'Total Papers', value: '—', icon: FileText, accent: 'from-primary to-secondary' },
  { label: 'Authors', value: '—', icon: MessageCircle, accent: 'from-secondary to-accent' },
  { label: 'Publishers', value: '—', icon: ChartBar, accent: 'from-accent to-primary' },
  { label: 'Vector Chunks', value: '—', icon: UploadCloud, accent: 'from-primary to-accent' },
]

export default function HomePage() {
  const [papers, setPapers] = useState([])
  const [analytics, setAnalytics] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    async function loadData() {
      try {
        const [papersResponse, analyticsResponse] = await Promise.all([
          fetchPapers(),
          fetchAnalytics(),
        ])

        setPapers(papersResponse.papers || [])
        setAnalytics(analyticsResponse)
      } catch (error) {
        console.error('Failed to load dashboard data', error)
      } finally {
        setLoading(false)
      }
    }
    loadData()
  }, [])

  return (
    <div className="space-y-8">
      <section className="glass-card relative overflow-hidden rounded-[2rem] border border-white/30 bg-white/80 p-10 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="pointer-events-none absolute inset-0 bg-hero-gradient opacity-80" />
        <div className="relative grid gap-10 lg:grid-cols-[1.2fr_0.8fr] lg:items-center">
          <div className="space-y-6">
            <span className="inline-flex rounded-full bg-indigo-100 px-4 py-2 text-xs font-semibold uppercase tracking-[0.24em] text-indigo-700 dark:bg-indigo-500/15 dark:text-indigo-200">
              AI-Powered Research Assistant
            </span>
            <h1 className="max-w-2xl text-4xl font-semibold tracking-tight text-slate-950 dark:text-white sm:text-5xl">
              ResearchMate AI brings your literature review into one elegant workspace.
            </h1>
            <p className="max-w-xl text-base leading-7 text-slate-600 dark:text-slate-300">
              Search, summarize, compare and analyze research papers using advanced retrieval augmented generation and premium AI workflows.
            </p>
            <div className="flex flex-wrap gap-4">
              <button className="rounded-3xl bg-gradient-to-r from-primary to-secondary px-6 py-3 text-sm font-semibold text-white shadow-soft transition hover:-translate-y-1 hover:shadow-glass">
                Upload Paper
              </button>
              <button className="rounded-3xl border border-slate-200 bg-white/90 px-6 py-3 text-sm font-semibold text-slate-800 shadow-sm transition hover:-translate-y-1 hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-900/80 dark:text-slate-100 dark:hover:bg-slate-800">
                Start Chat
              </button>
            </div>
          </div>
          <motion.div initial={{ scale: 0.95, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ duration: 0.5 }} className="rounded-[1.75rem] border border-slate-200/60 bg-slate-50/60 p-8 shadow-soft dark:border-slate-700/60 dark:bg-slate-900/70">
            <div className="h-72 rounded-[1.5rem] bg-gradient-to-br from-primary to-accent p-6 text-white shadow-glass">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm uppercase tracking-[0.24em] text-cyan-100/80">Fast insights</p>
                  <h2 className="mt-4 text-2xl font-semibold">Research in seconds</h2>
                </div>
                <UploadCloud className="h-8 w-8" />
              </div>
              <div className="mt-10 grid gap-4">
              <div className="rounded-3xl bg-white/10 p-5 backdrop-blur-xl">
                <p className="text-sm text-slate-100/90">Active projects</p>
                <p className="mt-2 text-3xl font-semibold">{analytics ? analytics.total_papers : '—'}</p>
              </div>
              <div className="rounded-3xl bg-white/10 p-5 backdrop-blur-xl">
                <p className="text-sm text-slate-100/90">New citations</p>
                <p className="mt-2 text-3xl font-semibold">{analytics ? analytics.total_chunks : '—'}</p>
              </div>
            </div>
            </div>
          </motion.div>
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {staticStats.map((item) => (
          <StatCard key={item.label} label={item.label} value={item.value} icon={item.icon} accent={item.accent} />
        ))}
      </section>

      <section className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-6 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Recent Papers</p>
            <h2 className="mt-2 text-2xl font-semibold text-slate-950 dark:text-white">Review your latest uploads</h2>
          </div>
          <button className="rounded-3xl bg-slate-900 px-4 py-3 text-sm font-semibold text-white transition hover:bg-slate-800">
            View All Papers
          </button>
        </div>

        {loading ? (
          <div className="rounded-[1.75rem] border border-slate-200 bg-slate-50 p-10 text-center text-slate-500 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300">
            Loading recent papers...
          </div>
        ) : (
          <RecentTable papers={papers} />
        )}
      </section>
    </div>
  )
}
