import { BrowserRouter } from 'react-router-dom'
import { AppRouter } from './router/AppRouter'
import { ThemeProvider } from './store/ThemeContext'
import { SettingsProvider } from './store/SettingsContext'
import { ToastProvider } from './store/ToastContext'
import { HistoryProvider } from './store/HistoryContext'
import { HealthProvider } from './store/HealthContext'
import { LanguagesProvider } from './store/LanguagesContext'

function App() {
  return (
    <ThemeProvider>
      <SettingsProvider>
        <ToastProvider>
          <HistoryProvider>
            <HealthProvider>
              <LanguagesProvider>
                <BrowserRouter>
                  <AppRouter />
                </BrowserRouter>
              </LanguagesProvider>
            </HealthProvider>
          </HistoryProvider>
        </ToastProvider>
      </SettingsProvider>
    </ThemeProvider>
  )
}

export default App
