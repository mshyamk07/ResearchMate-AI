import { AnimatePresence, motion } from 'framer-motion'
import { Route, Routes, useLocation } from 'react-router-dom'
import { DashboardLayout } from './layouts/DashboardLayout'
import HomePage from './pages/HomePage'
import UploadPage from './pages/UploadPage'
import ChatPage from './pages/ChatPage'
import SummaryPage from './pages/SummaryPage'
import ComparePage from './pages/ComparePage'
import ResearchGapPage from './pages/ResearchGapPage'
import AnalyticsPage from './pages/AnalyticsPage'
import CitationPage from './pages/CitationPage'
import SettingsPage from './pages/SettingsPage'
import ErrorBoundary from './components/ErrorBoundary'

function App() {
  const location = useLocation()
  console.log('ResearchMate: App render', location.pathname)

  return (
    <AnimatePresence mode="wait">
      <ErrorBoundary>
        <Routes location={location} key={location.pathname}>
        <Route path="/" element={<DashboardLayout />}>
          <Route index element={<HomePage />} />
          <Route path="upload" element={<UploadPage />} />
          <Route path="chat" element={<ChatPage />} />
          <Route path="summary" element={<SummaryPage />} />
          <Route path="compare" element={<ComparePage />} />
          <Route path="research-gap" element={<ResearchGapPage />} />
          <Route path="analytics" element={<AnalyticsPage />} />
          <Route path="citations" element={<CitationPage />} />
          <Route path="settings" element={<SettingsPage />} />
        </Route>
        </Routes>
      </ErrorBoundary>
    </AnimatePresence>
  )
}

export default App
