import { Route, Routes } from 'react-router-dom'
import { AppLayout } from '../components/layout/AppLayout'
import { DashboardPage } from '../pages/DashboardPage'
import { TranslatePage } from '../pages/TranslatePage'
import { HistoryPage } from '../pages/HistoryPage'
import { SpeechPage } from '../pages/SpeechPage'
import { OCRPage } from '../pages/OCRPage'
import { DocumentsPage } from '../pages/DocumentsPage'
import { AnalyticsPage } from '../pages/AnalyticsPage'
import { BenchmarksPage } from '../pages/BenchmarksPage'
import { SettingsPage } from '../pages/SettingsPage'
import { AboutPage } from '../pages/AboutPage'
import { NotFoundPage } from '../pages/NotFoundPage'

export function AppRouter() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/translate" element={<TranslatePage />} />
        <Route path="/speech" element={<SpeechPage />} />
        <Route path="/ocr" element={<OCRPage />} />
        <Route path="/documents" element={<DocumentsPage />} />
        <Route path="/analytics" element={<AnalyticsPage />} />
        <Route path="/benchmarks" element={<BenchmarksPage />} />
        <Route path="/history" element={<HistoryPage />} />
        <Route path="/settings" element={<SettingsPage />} />
        <Route path="/about" element={<AboutPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  )
}
