import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import App from './App'
import './index.css'

console.log('ResearchMate: mounting React app')

// Global error handlers to capture runtime issues
window.addEventListener('error', (e) => {
  console.error('ResearchMate: window error', e.error || e.message, e)
})
window.addEventListener('unhandledrejection', (e) => {
  console.error('ResearchMate: unhandled rejection', e.reason)
})

try {
  const rootEl = document.getElementById('root')
  if (!rootEl) console.error('ResearchMate: root element not found')
  ReactDOM.createRoot(rootEl).render(
    <React.StrictMode>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </React.StrictMode>,
  )
} catch (err) {
  console.error('ResearchMate: render failed', err)
  // leave the fallback message in the DOM so the user sees guidance
}
