import { useEffect, useState } from 'react'

const storageKey = 'researchmate-theme'

export function useTheme() {
  const [theme, setTheme] = useState('light')

  useEffect(() => {
    const stored = window.localStorage.getItem(storageKey)
    const initial = stored === 'dark' ? 'dark' : 'light'
    setTheme(initial)
    document.body.classList.toggle('dark', initial === 'dark')
  }, [])

  useEffect(() => {
    document.body.classList.toggle('dark', theme === 'dark')
    window.localStorage.setItem(storageKey, theme)
  }, [theme])

  const toggleTheme = () => setTheme((value) => (value === 'dark' ? 'light' : 'dark'))

  return { theme, toggleTheme }
}
