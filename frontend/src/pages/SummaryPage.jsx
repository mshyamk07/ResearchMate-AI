import { motion } from 'framer-motion'
import { BookOpen, CheckCircle2, Sparkles } from 'lucide-react'

const sections = [
  { label: 'Research Problem', icon: BookOpen, value: 'Understanding how to retrieve scientific evidence with fewer queries.' },
  { label: 'Objective', icon: Sparkles, value: 'Enable fast, accurate research summaries from PDF literature.' },
  { label: 'Dataset', icon: CheckCircle2, value: 'Academic articles, conference papers, and preprints across ML research.' },
  { label: 'Methodology', icon: BookOpen, value: 'Hybrid embedding retrieval with structured prompt synthesis.' },
  { label: 'Models', icon: Sparkles, value: 'LLMs + semantic vector search for high-fidelity summaries.' },
  { label: 'Results', icon: CheckCircle2, value: 'Improved precision in paper comparisons and gap detection.' },
  { label: 'Limitations', icon: BookOpen, value: 'Some sections may require manual validation for domain-specific accuracy.' },
  { label: 'Future Work', icon: Sparkles, value: 'Add automated citation extraction and multi-document synthesis.' },
]

export default function SummaryPage() {
  return (
    <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }} className="space-y-8">
      <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Paper Summary</p>
            <h2 className="text-3xl font-semibold text-slate-950 dark:text-white">Insightful summary cards for every paper.</h2>
          </div>
          <button className="inline-flex items-center gap-2 rounded-3xl bg-gradient-to-r from-secondary to-accent px-5 py-3 text-sm font-semibold text-white shadow-soft transition hover:-translate-y-1">
            <BookOpen className="h-4 w-4" /> Save Summary
          </button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        {sections.map((section, index) => (
          <motion.article key={section.label} whileHover={{ y: -6 }} className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-6 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
            <div className="flex items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <div className="inline-flex h-12 w-12 items-center justify-center rounded-3xl bg-gradient-to-br from-primary to-secondary text-white shadow-soft">
                  <section.icon className="h-5 w-5" />
                </div>
                <div>
                  <p className="text-sm font-semibold text-slate-900 dark:text-white">{section.label}</p>
                  <p className="text-sm text-slate-500 dark:text-slate-400">Expand for more context</p>
                </div>
              </div>
              <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold uppercase tracking-[0.24em] text-slate-600 dark:bg-slate-900 dark:text-slate-300">Live</span>
            </div>
            <p className="mt-6 text-sm leading-7 text-slate-600 dark:text-slate-300">{section.value}</p>
          </motion.article>
        ))}
      </div>
    </motion.div>
  )
}
