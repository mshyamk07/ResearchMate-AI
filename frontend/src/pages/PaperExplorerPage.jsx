import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { fetchPapers } from '../lib/api'

export default function PaperExplorerPage() {
  const [papers, setPapers] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    async function loadPapers() {
      try {
        const data = await fetchPapers()
        setPapers(data.papers || [])
      } catch (error) {
        console.error('Failed to load papers', error)
      } finally {
        setLoading(false)
      }
    }
    loadPapers()
  }, [])

  return (
    <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.35 }} className="space-y-8">
      <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Paper Explorer</p>
            <h2 className="text-3xl font-semibold text-slate-950 dark:text-white">Browse uploaded research.</h2>
          </div>
        </div>
      </div>

      {loading ? (
        <div className="rounded-[2rem] border border-slate-200 bg-slate-50 p-10 text-center text-slate-500 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300">
          Loading papers...
        </div>
      ) : (
        <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-6 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200 text-left text-sm dark:divide-slate-800">
              <thead className="bg-slate-100 dark:bg-slate-950/80">
                <tr>
                  <th className="px-6 py-4 font-semibold text-slate-500 dark:text-slate-400">Title</th>
                  <th className="px-6 py-4 font-semibold text-slate-500 dark:text-slate-400">Author</th>
                  <th className="px-6 py-4 font-semibold text-slate-500 dark:text-slate-400">Publisher</th>
                  <th className="px-6 py-4 font-semibold text-slate-500 dark:text-slate-400">Year</th>
                  <th className="px-6 py-4 font-semibold text-slate-500 dark:text-slate-400">Chunks</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
                {papers.map((paper) => (
                  <tr key={paper.id || paper.paper_id || paper.title} className="hover:bg-slate-100 dark:hover:bg-slate-900">
                    <td className="px-6 py-5 font-semibold text-slate-900 dark:text-white">{paper.title || 'Untitled'}</td>
                    <td className="px-6 py-5 text-slate-600 dark:text-slate-300">{paper.author || 'Unknown'}</td>
                    <td className="px-6 py-5 text-slate-600 dark:text-slate-300">{paper.publisher || 'Unknown'}</td>
                    <td className="px-6 py-5 text-slate-600 dark:text-slate-300">{(paper.publication_date || '').slice(0, 4) || 'N/A'}</td>
                    <td className="px-6 py-5 text-slate-600 dark:text-slate-300">{paper.chunks ?? '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </motion.div>
  )
}
