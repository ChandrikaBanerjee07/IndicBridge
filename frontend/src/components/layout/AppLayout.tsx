import { useState } from 'react'
import { Outlet } from 'react-router-dom'
import { Navbar } from './Navbar'
import { Sidebar } from './Sidebar'
import { Footer } from './Footer'
import { ToastContainer } from '../feedback/ToastContainer'

export function AppLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <div className="min-h-screen">
      <Navbar onToggleSidebar={() => setSidebarOpen((open) => !open)} />

      <div className="mx-auto flex w-full max-w-7xl gap-4 px-2 sm:px-4">
        <Sidebar open={sidebarOpen} onNavigate={() => setSidebarOpen(false)} />

        <main className="min-w-0 flex-1 py-4">
          <Outlet />
        </main>
      </div>

      <Footer />
      <ToastContainer />
    </div>
  )
}
