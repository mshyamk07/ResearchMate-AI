import { useMemo, useState } from 'react'
import { motion } from 'framer-motion'
import { CloudUpload, CheckCircle2, FileText } from 'lucide-react'
import { uploadPaper, fetchPapers } from '../lib/api'

const uploads = [
  { name: 'alice_research_paper.pdf', size: '4.2 MB', status: 'complete' },
  { name: '2025_paper_survey.pdf', size: '2.8 MB', status: 'uploading' },
]

export default function UploadPage() {
  const [selectedFile, setSelectedFile] = useState(null)
  const [uploadStatus, setUploadStatus] = useState('')
  const [papers, setPapers] = useState([])
  const [loading, setLoading] = useState(true)

  const uploadButtonLabel = useMemo(() => {
    if (uploadStatus === 'uploading') return 'Uploading...'
    if (uploadStatus === 'success') return 'Uploaded'
    if (uploadStatus === 'error') return 'Retry upload'
    return 'Select files'
  }, [uploadStatus])

  const handleFileChange = (event) => {
    setSelectedFile(event.target.files?.[0] || null)
  }

  const handleUpload = async () => {
    if (!selectedFile) return
    setUploadStatus('uploading')
    try {
      await uploadPaper(selectedFile)
      setUploadStatus('success')
      const response = await fetchPapers()
      setPapers(response.papers || [])
    } catch (error) {
      console.error(error)
      setUploadStatus('error')
    }
  }

  return (
    <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }} className="space-y-8">
      <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Upload Papers</p>
            <h2 className="mt-3 text-3xl font-semibold text-slate-950 dark:text-white">Drag, drop, and manage research uploads.</h2>
          </div>
          <button className="inline-flex items-center gap-2 rounded-3xl bg-gradient-to-r from-primary to-secondary px-5 py-3 text-sm font-semibold text-white shadow-soft transition hover:-translate-y-1">
            <CloudUpload className="h-5 w-5" /> Upload PDF
          </button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
          <div className="flex h-[340px] flex-col items-center justify-center rounded-[1.75rem] border border-dashed border-slate-300 bg-slate-50/80 p-8 text-center dark:border-slate-700 dark:bg-slate-900/80">
            <CloudUpload className="mb-4 h-12 w-12 text-primary" />
            <h3 className="text-2xl font-semibold text-slate-950 dark:text-white">Drop files here</h3>
            <p className="mt-3 text-sm leading-7 text-slate-600 dark:text-slate-400">
              Upload multiple PDFs at once, then process summaries, comparisons, and analytics in one workspace.
            </p>
            <label className="mt-8 inline-flex cursor-pointer items-center rounded-3xl bg-primary px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-600">
              <span>Select file</span>
              <input type="file" accept="application/pdf" className="sr-only" onChange={handleFileChange} />
            </label>
            <button onClick={handleUpload} className="mt-4 rounded-3xl bg-slate-900 px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate-800" disabled={!selectedFile || uploadStatus === 'uploading'}>
              {uploadButtonLabel}
            </button>
          </div>
        </div>

        <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Upload queue</p>
              <h3 className="mt-2 text-xl font-semibold text-slate-950 dark:text-white">File progress</h3>
            </div>
            <div className="inline-flex rounded-3xl bg-slate-100 px-3 py-2 text-xs font-semibold text-slate-700 dark:bg-slate-900 dark:text-slate-100">
              Active uploads
            </div>
          </div>

          <div className="mt-8 space-y-4">
            {uploads.map((file) => (
              <div key={file.name} className="rounded-[1.5rem] border border-slate-200 bg-slate-50 p-4 dark:border-slate-700 dark:bg-slate-900">
                <div className="flex items-center justify-between gap-4">
                  <div>
                    <p className="font-semibold text-slate-900 dark:text-white">{file.name}</p>
                    <p className="text-sm text-slate-500 dark:text-slate-400">{file.size}</p>
                  </div>
                  <div className="inline-flex items-center gap-2 rounded-full bg-slate-100 px-3 py-2 text-xs font-semibold text-slate-700 dark:bg-slate-800 dark:text-slate-200">
                    <span>{file.status === 'complete' ? 'Complete' : 'Uploading'}</span>
                    {file.status === 'complete' ? <CheckCircle2 className="h-4 w-4 text-emerald-500" /> : <div className="h-4 w-4 animate-pulse rounded-full bg-primary" />}
                  </div>
                </div>
                <div className="mt-4 h-2 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
                  <div className={`h-full rounded-full ${file.status === 'complete' ? 'bg-gradient-to-r from-primary to-accent' : 'bg-primary/80'}`} style={{ width: file.status === 'complete' ? '100%' : '62%' }} />
                </div>
              </div>
            ))}
            {selectedFile && (
              <div className="rounded-[1.5rem] border border-slate-200 bg-slate-50 p-4 text-sm text-slate-600 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300">
                Selected file: <span className="font-semibold text-slate-900 dark:text-white">{selectedFile.name}</span>
              </div>
            )}
            {uploadStatus === 'success' && (
              <div className="rounded-[1.5rem] border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-700 dark:border-emerald-400/40 dark:bg-emerald-900/20 dark:text-emerald-200">
                Upload successful! The paper list will refresh automatically.
              </div>
            )}
            {uploadStatus === 'error' && (
              <div className="rounded-[1.5rem] border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700 dark:border-rose-400/40 dark:bg-rose-900/20 dark:text-rose-200">
                Upload failed. Please try again with a valid PDF.
              </div>
            )}
          </div>
        </div>
      </div>
    </motion.div>
  )
}
