
export function RecentTable({ papers = [] }) {
  if (!papers.length) {
    return (
      <div className="rounded-3xl border border-slate-200 bg-slate-50 p-10 text-center dark:border-slate-700 dark:bg-slate-900">
        <p className="font-medium text-slate-700 dark:text-slate-200">
          No papers uploaded yet.
        </p>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
          Upload your first research paper to get started.
        </p>
      </div>
    )
  }

  const getText = (value) => {
    if (Array.isArray(value)) return value.join(', ')
    if (typeof value === 'string' || typeof value === 'number') {
      return String(value)
    }
    return '—'
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left">
        <thead>
          <tr className="border-b border-slate-200 text-xs uppercase tracking-wider text-slate-500 dark:border-slate-700 dark:text-slate-400">
            <th className="px-4 py-4">Paper</th>
            <th className="px-4 py-4">Authors</th>
            <th className="px-4 py-4">Year</th>
          </tr>
        </thead>

        <tbody>
          {papers.map((paper, index) => (
            <tr
              key={paper.id || paper.paper_id || index}
              className="border-b border-slate-100 transition hover:bg-slate-50 dark:border-slate-800 dark:hover:bg-slate-900"
            >
              <td className="max-w-sm px-4 py-4 font-medium text-slate-800 dark:text-slate-100">
                {getText(
                  paper.title || paper.paper_title || paper.filename
                )}
              </td>

              <td className="px-4 py-4 text-sm text-slate-600 dark:text-slate-300">
                {getText(paper.authors || paper.author)}
              </td>

              <td className="px-4 py-4 text-sm text-slate-600 dark:text-slate-300">
                {getText(paper.year || paper.publication_year)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}