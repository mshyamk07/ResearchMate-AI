import { AnimatePresence, motion } from 'framer-motion'
import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import { Send, RefreshCcw } from 'lucide-react'
import { chatWithPapers } from '../lib/api'

const initialMessages = [
  { role: 'assistant', text: 'I found relevant results from your uploaded papers. Would you like a comparison or a summary first?' },
]

export default function ChatPage() {
  const [messages, setMessages] = useState(initialMessages)
  const [input, setInput] = useState('')
  const [paperId, setPaperId] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSend = async () => {
    if (!input.trim()) return
    setError('')
    const userMessage = input.trim()
    setMessages((current) => [...current, { role: 'user', text: userMessage }])
    setInput('')
    setLoading(true)

    try {
      const response = await chatWithPapers(userMessage, paperId || null, 5)
      const assistantText = typeof response.ai_answer === 'string' ? response.ai_answer : JSON.stringify(response.ai_answer, null, 2)
      setMessages((current) => [...current, { role: 'assistant', text: assistantText }])
    } catch (err) {
      console.error(err)
      setError('Unable to fetch a response from the server. Please try again.')
      setMessages((current) => [...current, { role: 'assistant', text: 'I could not process that request right now.' }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }} className="grid gap-6 xl:grid-cols-[320px_1fr]">
      <aside className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-6 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="mb-6 flex items-center justify-between gap-3">
          <div>
            <p className="text-sm font-semibold text-slate-900 dark:text-white">Conversation history</p>
            <p className="text-sm text-slate-500 dark:text-slate-400">Saved sessions and source prompts</p>
          </div>
        </div>
        <div className="space-y-3">
          {['Research overview', 'Method comparison', 'Gap analysis'].map((label) => (
            <button key={label} className="w-full rounded-3xl border border-slate-200 bg-white px-4 py-3 text-left text-sm font-medium text-slate-700 transition hover:border-primary hover:text-primary dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100 dark:hover:text-cyan-200">
              {label}
            </button>
          ))}
        </div>
      </aside>

      <section className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-6 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Research Chat</p>
            <h2 className="text-2xl font-semibold text-slate-950 dark:text-white">Ask your papers anything</h2>
          </div>
          <button onClick={handleSend} disabled={loading || !input.trim()} className="inline-flex items-center gap-2 rounded-3xl bg-primary px-4 py-3 text-sm font-semibold text-white shadow-soft transition hover:bg-indigo-600 disabled:opacity-60">
            <RefreshCcw className="h-4 w-4" /> Regenerate
          </button>
        </div>

        <div className="mb-6 grid gap-3 sm:grid-cols-[1fr_auto]">
          <input
            value={paperId}
            onChange={(e) => setPaperId(e.target.value)}
            placeholder="Optional paper ID to focus search"
            className="rounded-3xl border border-slate-200 bg-white/90 px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-primary focus:ring-2 focus:ring-primary/20 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
          />
          <div className="rounded-3xl bg-slate-50 px-4 py-3 text-sm text-slate-600 dark:bg-slate-900 dark:text-slate-300">
            {loading ? 'Waiting for AI...' : 'Ready to query'}
          </div>
        </div>

        <div className="space-y-4">
          <AnimatePresence initial={false} mode="popLayout">
            {messages.map((message, index) => (
              <motion.div key={`${message.role}-${index}`} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -12 }} className={`rounded-[1.75rem] px-5 py-4 shadow-sm ${message.role === 'assistant' ? 'bg-slate-100 text-slate-900 dark:bg-slate-900 dark:text-slate-100' : 'bg-primary/10 text-slate-900 dark:bg-primary/20 dark:text-white'}`}>
                <div className="mb-3 flex items-center justify-between gap-4">
                  <p className="text-xs uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">{message.role === 'assistant' ? 'AI response' : 'You'}</p>
                </div>
                <ReactMarkdown className="prose prose-sm max-w-none text-slate-800 dark:prose-invert dark:text-slate-100">{message.text}</ReactMarkdown>
              </motion.div>
            ))}
          </AnimatePresence>
          {error && <p className="text-sm text-rose-600 dark:text-rose-300">{error}</p>}
        </div>

        <div className="mt-6 rounded-[1.75rem] border border-slate-200 bg-slate-50 p-4 dark:border-slate-700 dark:bg-slate-900">
          <div className="flex items-end gap-3">
            <textarea value={input} onChange={(e) => setInput(e.target.value)} rows={1} placeholder="Ask ResearchMate about your papers..." className="min-h-[80px] w-full resize-none rounded-3xl border border-transparent bg-white/90 p-4 text-sm outline-none transition focus:border-primary focus:ring-2 focus:ring-primary/20 dark:bg-slate-950 dark:text-slate-100" />
            <button onClick={handleSend} disabled={loading || !input.trim()} className="inline-flex h-12 items-center justify-center rounded-3xl bg-primary px-5 text-sm font-semibold text-white transition hover:bg-indigo-600 disabled:opacity-60">
              <Send className="h-4 w-4" />
            </button>
          </div>
        </div>
      </section>
    </motion.div>
  )
}
