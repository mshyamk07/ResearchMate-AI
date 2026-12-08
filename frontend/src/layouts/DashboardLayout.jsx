import { motion } from 'framer-motion'
import { Outlet, NavLink } from 'react-router-dom'
import { useTheme } from '../hooks/useTheme'
import { Logo } from '../components/ui/Logo'
import { SidebarItem } from '../components/ui/SidebarItem'
import { SidebarFooter } from '../components/ui/SidebarFooter'
import {
  Home,
  Upload,
  MessageCircle,
  FileText,
  LayoutGrid,
  Activity,
  Download,
  Settings,
} from 'lucide-react'

const links = [
  { label: 'Home', to: '/', icon: Home },
  { label: 'Upload', to: '/upload', icon: Upload },
  { label: 'Chat', to: '/chat', icon: MessageCircle },
  { label: 'Summary', to: '/summary', icon: FileText },
  { label: 'Compare', to: '/compare', icon: LayoutGrid },
  { label: 'Research Gap', to: '/research-gap', icon: Activity },
  { label: 'Analytics', to: '/analytics', icon: Activity },
  { label: 'Citations', to: '/citations', icon: Download },
  { label: 'Settings', to: '/settings', icon: Settings },
]

export function DashboardLayout() {
  const { theme, toggleTheme } = useTheme()
  console.log('ResearchMate: DashboardLayout render')

  return (
    <div className="min-h-screen bg-surface text-slate-900 dark:bg-surfaceDark dark:text-slate-100">
      <div className="grid min-h-screen grid-cols-[auto_1fr] overflow-hidden">
        <aside className="glass-card z-20 flex min-h-screen w-[280px] flex-col border border-white/20 bg-white/70 p-5 shadow-glass backdrop-blur-xl dark:border-slate-700/40 dark:bg-slate-950/70 md:w-[260px]">
          <div className="mb-8 flex items-center justify-between gap-3">
            <Logo />
          </div>

          <div className="space-y-2">
            <button className="flex w-full items-center justify-center rounded-3xl bg-gradient-to-r from-primary to-secondary px-4 py-3 text-sm font-semibold text-white shadow-soft transition-transform duration-300 hover:-translate-y-1">
              New Chat
            </button>
          </div>

          <nav className="mt-8 flex-1 space-y-1">
            {links.map((link) => (
              <SidebarItem key={link.to} to={link.to} icon={link.icon} label={link.label} />
            ))}
          </nav>

          <SidebarFooter theme={theme} toggleTheme={toggleTheme} />
        </aside>

        <main className="relative overflow-hidden px-6 py-6 md:px-8">
          <motion.div
            className="page-transition min-h-screen"
            initial={{ opacity: 0, y: 18 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -18 }}
            transition={{ duration: 0.4, ease: 'easeOut' }}
          >
            <div className="flex flex-col gap-6">
              <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                <div className="relative w-full max-w-xl">
                  <input
                    type="search"
                    placeholder="Search papers, chat, or analyze..."
                    className="w-full rounded-3xl border border-slate-200 bg-white/80 px-4 py-3 text-sm shadow-sm outline-none transition focus:border-primary focus:ring-2 focus:ring-primary/20 dark:border-slate-700 dark:bg-slate-900/80 dark:text-slate-100"
                  />
                </div>
                <div className="flex items-center gap-3">
                  <button className="rounded-3xl border border-slate-200 bg-white/80 px-4 py-3 text-sm font-medium text-slate-700 shadow-sm transition hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900/80 dark:text-slate-100 dark:hover:bg-slate-800">
                    Upload PDF
                  </button>
                  <button className="inline-flex h-12 w-12 items-center justify-center rounded-3xl bg-slate-100 text-slate-700 shadow-sm transition hover:bg-slate-200 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800">
                    <span className="sr-only">Notifications</span>
                    <div className="relative inline-flex h-5 w-5 items-center justify-center rounded-full bg-accent text-white">!</div>
                  </button>
                  <button onClick={toggleTheme} className="inline-flex h-12 w-12 items-center justify-center rounded-3xl bg-slate-100 text-slate-700 shadow-sm transition hover:bg-slate-200 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800">
                    {theme === 'dark' ? '☀️' : '🌙'}
                  </button>
                  <div className="inline-flex h-12 w-12 items-center justify-center rounded-3xl bg-gradient-to-br from-primary to-secondary text-white shadow-soft">
                    <span className="text-sm font-semibold">RM</span>
                  </div>
                </div>
              </div>
              <Outlet />
            </div>
          </motion.div>
        </main>
      </div>
    </div>
  )
}
