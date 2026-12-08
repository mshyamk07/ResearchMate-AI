import { motion } from 'framer-motion'
import { ArrowRight, Columns3, BarChart3 } from 'lucide-react'

const stats = [
  { label: 'Total citations', value: '1,248' },
  { label: 'Shared methods', value: '8' },
  { label: 'Novel contributions', value: '3' },
  { label: 'Confidence score', value: '94%' },
]

const comparison = [
  { feature: 'Model type', paper1: 'Hybrid retriever', paper2: 'Dense semantic search' },
  { feature: 'Dataset', paper1: 'Multi-domain corpus', paper2: 'Single-domain abstracts' },
  { feature: 'Evaluation metric', paper1: 'Precision / Recall', paper2: 'ROUGE / BLEU' },
  { feature: 'Latency', paper1: '280ms', paper2: '420ms' },
]

export default function ComparePage() {
  return (
    <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }} className="space-y-8">
      <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Paper comparison</p>
            <h2 className="text-3xl font-semibold text-slate-950 dark:text-white">Compare research findings side-by-side.</h2>
          </div>
          <button className="inline-flex items-center gap-2 rounded-3xl bg-gradient-to-r from-primary to-secondary px-5 py-3 text-sm font-semibold text-white shadow-soft transition hover:-translate-y-1">
            <Columns3 className="h-4 w-4" /> New comparison
          </button>
        </div>
      </div>

      <div className="grid gap-6 xl:grid-cols-[1fr_0.75fr]">
        <section className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
          <div className="flex flex-wrap items-center justify-between gap-6">
            <div>
              <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Snapshot</p>
              <h3 className="mt-3 text-2xl font-semibold text-slate-950 dark:text-white">Comparison overview</h3>
            </div>
            <div className="inline-flex items-center gap-2 rounded-full bg-slate-100 px-4 py-2 text-sm font-semibold text-slate-700 dark:bg-slate-900 dark:text-slate-200">
              <BarChart3 className="h-4 w-4" /> High confidence
            </div>
          </div>

          <div className="mt-8 grid gap-4 sm:grid-cols-2">
            {stats.map((item) => (
              <div key={item.label} className="rounded-[1.75rem] border border-slate-200 bg-slate-50 p-5 dark:border-slate-700 dark:bg-slate-900">
                <p className="text-sm text-slate-500 dark:text-slate-400">{item.label}</p>
                <p className="mt-3 text-2xl font-semibold text-slate-950 dark:text-white">{item.value}</p>
              </div>
            ))}
          </div>
        </section>

        <section className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
          <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Paper IDs</p>
          <div className="mt-4 grid gap-4">
            <div className="rounded-[1.75rem] border border-slate-200 bg-slate-50 p-4 dark:border-slate-700 dark:bg-slate-900">
              <p className="text-sm font-semibold text-slate-900 dark:text-white">Paper 1</p>
              <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">/papers/abstract-2025</p>
            </div>
            <div className="rounded-[1.75rem] border border-slate-200 bg-slate-50 p-4 dark:border-slate-700 dark:bg-slate-900">
              <p className="text-sm font-semibold text-slate-900 dark:text-white">Paper 2</p>
              <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">/papers/hybrid-retrieval</p>
            </div>
          </div>
        </section>
      </div>

      <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <table className="min-w-full divide-y divide-slate-200 text-left dark:divide-slate-700">
          <thead>
            <tr className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">
              <th className="px-4 py-4">Feature</th>
              <th className="px-4 py-4">Paper 1</th>
              <th className="px-4 py-4">Paper 2</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
            {comparison.map((row) => (
              <tr key={row.feature} className="text-sm text-slate-700 dark:text-slate-200">
                <td className="px-4 py-4 font-semibold">{row.feature}</td>
                <td className="px-4 py-4">{row.paper1}</td>
                <td className="px-4 py-4">{row.paper2}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </motion.div>
  )
}
