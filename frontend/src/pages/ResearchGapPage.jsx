import { motion } from 'framer-motion'
import { Lightbulb, ListChecks, Search } from 'lucide-react'

const gapItems = [
  { title: 'Explicit gap', description: 'The study identifies a direct need for scalable retrieval strategies in low-resource research environments.' },
  { title: 'Inferred gap', description: 'There is an opportunity to combine document-level citation awareness with adaptive summarization.' },
  { title: 'Opportunity', description: 'Use rule-based synthesis to unify gaps across multiple related papers automatically.' },
]

export default function ResearchGapPage() {
  return (
    <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }} className="space-y-8">
      <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Research gap analysis</p>
            <h2 className="text-3xl font-semibold text-slate-950 dark:text-white">Pinpoint what’s missing in the literature.</h2>
          </div>
          <button className="inline-flex items-center gap-2 rounded-3xl bg-primary px-5 py-3 text-sm font-semibold text-white shadow-soft transition hover:bg-indigo-600">
            <Search className="h-4 w-4" /> Analyze gaps
          </button>
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-3">
        {gapItems.map((item) => (
          <motion.div key={item.title} whileHover={{ y: -6 }} className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-6 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
            <div className="mb-4 inline-flex items-center gap-3 rounded-3xl bg-slate-100 px-3 py-2 text-sm font-semibold text-slate-700 dark:bg-slate-900 dark:text-slate-200">
              <Lightbulb className="h-4 w-4 text-primary" />
              {item.title}
            </div>
            <p className="text-sm leading-7 text-slate-600 dark:text-slate-300">{item.description}</p>
          </motion.div>
        ))}
      </div>

      <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Data source</p>
            <h3 className="text-2xl font-semibold text-slate-950 dark:text-white">Documents powering the gap analysis</h3>
          </div>
          <button className="rounded-full bg-slate-100 px-4 py-2 text-sm font-semibold text-slate-700 transition hover:bg-slate-200 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800">
            View source list
          </button>
        </div>

        <div className="mt-8 grid gap-4 sm:grid-cols-2">
          <div className="rounded-[1.75rem] border border-slate-200 bg-slate-50 p-5 dark:border-slate-700 dark:bg-slate-900">
            <p className="font-semibold text-slate-900 dark:text-white">PDF Sources</p>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">4 academic papers, 2 survey articles, 1 technical report</p>
          </div>
          <div className="rounded-[1.75rem] border border-slate-200 bg-slate-50 p-5 dark:border-slate-700 dark:bg-slate-900">
            <p className="font-semibold text-slate-900 dark:text-white">Inference mode</p>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">Explicit + inferred formulation for stronger research insights</p>
          </div>
        </div>
      </div>
    </motion.div>
  )
}
