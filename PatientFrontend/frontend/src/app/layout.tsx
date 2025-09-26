import type { ReactNode } from 'react'
import './globals.css'

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="bg-gradient-to-br from-slate-100 to-slate-200" suppressHydrationWarning={true}>
        <div className="min-h-screen">
          <header className="bg-gradient-to-r from-slate-700 to-slate-800 shadow-lg">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
              <div className="flex items-center h-16 space-x-3">
                <div className="w-8 h-8 bg-white rounded-lg flex items-center justify-center">
                  <span className="text-slate-700 font-bold text-sm">H</span>
                </div>
                <h1 className="text-xl font-bold text-white">Hiya Innovation: Dental Voice Agent</h1>
              </div>
            </div>
          </header>

          <main className="w-full">
            {children}
          </main>
        </div>
      </body>
    </html>
  )
}
