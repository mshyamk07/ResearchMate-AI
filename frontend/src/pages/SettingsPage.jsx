import { motion } from 'framer-motion'
import { Bell, CreditCard, ShieldCheck } from 'lucide-react'

const settings = [
  { title: 'Account', description: 'Manage your ResearchMate credentials and team preferences.' },
  { title: 'Notifications', description: 'Configure alerts for new paper uploads and summary readiness.' },
  { title: 'API access', description: 'Review your API keys, usage limits, and security settings.' },
]

export default function SettingsPage() {
  return (
    <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }} className="space-y-8">
      <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Settings</p>
            <h2 className="text-3xl font-semibold text-slate-950 dark:text-white">Customize your ResearchMate experience.</h2>
          </div>
          <button className="inline-flex items-center gap-2 rounded-3xl bg-primary px-5 py-3 text-sm font-semibold text-white shadow-soft transition hover:bg-indigo-600">
            <ShieldCheck className="h-4 w-4" /> Secure account
          </button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {settings.map((item, index) => (
          <div key={item.title} className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-6 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
            <div className="mb-4 inline-flex items-center gap-3 rounded-3xl bg-slate-100 px-3 py-2 text-sm font-semibold text-slate-700 dark:bg-slate-900 dark:text-slate-200">
              {index === 0 ? <CreditCard className="h-4 w-4 text-primary" /> : index === 1 ? <Bell className="h-4 w-4 text-primary" /> : <ShieldCheck className="h-4 w-4 text-primary" />}
              {item.title}
            </div>
            <p className="text-sm leading-7 text-slate-600 dark:text-slate-300">{item.description}</p>
          </div>
        ))}
      </div>

      <div className="glass-card rounded-[2rem] border border-white/30 bg-white/80 p-8 shadow-glass dark:border-slate-700/40 dark:bg-slate-950/70">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-slate-500 dark:text-slate-400">Subscription</p>
            <h3 className="text-2xl font-semibold text-slate-950 dark:text-white">Premium research plan</h3>
          </div>
          <button className="rounded-full bg-slate-100 px-4 py-2 text-sm font-semibold text-slate-700 transition hover:bg-slate-200 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800">
            Manage plan
          </button>
        </div>
        <div className="mt-8 grid gap-4 sm:grid-cols-2">
          <div className="rounded-[1.75rem] border border-slate-200 bg-slate-50 p-5 dark:border-slate-700 dark:bg-slate-900">
            <p className="text-sm text-slate-500 dark:text-slate-400">Active users</p>
            <p className="mt-3 text-2xl font-semibold text-slate-950 dark:text-white">12</p>
          </div>
          <div className="rounded-[1.75rem] border border-slate-200 bg-slate-50 p-5 dark:border-slate-700 dark:bg-slate-900">
            <p className="text-sm text-slate-500 dark:text-slate-400">Data retention</p>
            <p className="mt-3 text-2xl font-semibold text-slate-950 dark:text-white">18 months</p>
          </div>
        </div>
      </div>
    </motion.div>
  )
}
