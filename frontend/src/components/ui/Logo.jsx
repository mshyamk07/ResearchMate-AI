
import { BookOpen } from 'lucide-react'

export function Logo() {
  return (
    <div className="flex items-center gap-3">
      <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-primary to-secondary text-white shadow-soft">
        <BookOpen className="h-6 w-6" />
      </div>

      <div>
        <h1 className="text-lg font-bold tracking-tight text-slate-900 dark:text-white">
          ResearchMate
        </h1>
        <p className="text-xs font-medium text-slate-500 dark:text-slate-400">
          AI Research Workspace
        </p>
      </div>
    </div>
  )
}
