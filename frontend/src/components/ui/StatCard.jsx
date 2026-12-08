
export function StatCard({ label, value, icon: Icon, accent }) {
  return (
    <div className="glass-card rounded-3xl border border-slate-200/60 bg-white/80 p-6 shadow-soft dark:border-slate-700/60 dark:bg-slate-950/70">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-slate-500 dark:text-slate-400">
            {label}
          </p>
          <h3 className="mt-3 text-3xl font-bold text-slate-900 dark:text-white">
            {value}
          </h3>
        </div>

        <div className={`rounded-2xl bg-gradient-to-br ${accent} p-4 text-white shadow-soft`}>
          {Icon && <Icon className="h-6 w-6" />}
        </div>
      </div>
    </div>
  )
}