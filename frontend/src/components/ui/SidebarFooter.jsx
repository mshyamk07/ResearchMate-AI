
import { Sun, Moon } from 'lucide-react'

export function SidebarFooter({ theme, toggleTheme }) {
  return (
    <div className="mt-6 border-t border-slate-200 pt-5 dark:border-slate-700">
      <button
        onClick={toggleTheme}
        className="flex w-full items-center justify-between rounded-2xl px-4 py-3 text-sm font-medium text-slate-600 transition hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
      >
        <span className="flex items-center gap-3">
          {theme === 'dark' ? (
            <Sun className="h-5 w-5" />
          ) : (
            <Moon className="h-5 w-5" />
          )}
          {theme === 'dark' ? 'Light Mode' : 'Dark Mode'}
        </span>
      </button>

      <p className="mt-4 text-center text-xs text-slate-400">
        ResearchMate AI © 2026
      </p>
    </div>
  )
}
