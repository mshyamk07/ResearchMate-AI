import { motion } from 'framer-motion'
import { BookOpen, ClipboardList, FileText } from 'lucide-react'

const citations = [
  { title: 'Automatic citation extraction', info: 'Extract structured references from PDFs and generate BibTeX automatically.' },
  { title: 'Paper metadata', info: 'Capture authors, venues, and publication year from each document.' },
  { title: 'Citation quality', info: 'Rank citations by relevance and factual support to boost research confidence.' },
]

export default function CitationPage() {
  return (
    <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }} className="space-y-8">
      <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Citation hub</p>
            <h2 className="text-3xl font-semibold text-slate-950 dark:text-white">Keep every reference clean and accessible.</h2>
          </div>
          <button className="inline-flex items-center gap-2 rounded-3xl bg-gradient-to-r from-secondary to-accent px-5 py-3 text-sm font-semibold text-white shadow-soft transition hover:-translate-y-1">
            <ClipboardList className="h-4 w-4" /> Generate list
          </button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {citations.map((item) => (
          <div key={item.title} className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-6 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
            <div className="flex items-center gap-3">
              <div className="inline-flex h-12 w-12 items-center justify-center rounded-3xl bg-primary text-white shadow-soft">
                <FileText className="h-5 w-5" />
              </div>
              <div>
                <p className="text-sm font-semibold text-slate-900 dark:text-white">{item.title}</p>
              </div>
            </div>
            <p className="mt-4 text-sm leading-7 text-slate-600 dark:text-slate-300">{item.info}</p>
          </div>
        ))}
      </div>

      <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Reference format</p>
            <h3 className="text-2xl font-semibold text-slate-950 dark:text-white">Export citations for your manuscript.</h3>
          </div>
          <button className="rounded-full bg-slate-100 px-4 py-2 text-sm font-semibold text-slate-700 transition hover:bg-slate-200 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800">
            Export BibTeX
          </button>
        </div>

        <div className="mt-8 rounded-[2rem] border border-slate-200 bg-slate-50 p-6 dark:border-slate-700 dark:bg-slate-900">
          <pre className="whitespace-pre-wrap text-sm leading-6 text-slate-700 dark:text-slate-200">{`@article{A2025,
        author = {A. Researcher and B. Scientist},
        title = {Advanced Retrieval for Literature Review},
        journal = {AI Review Journal},
        year = {2025},
      }`}</pre>
        </div>
      </div>
    </motion.div>
  )
}
