import { Link, useLocation } from 'react-router-dom'
import { ReactNode } from 'react'
import { useTheme } from '@/hooks/useTheme'

interface LayoutProps {
  children: ReactNode
}

// Crisp SVG Icons
const Icons = {
  dashboard: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="3" width="7" height="7" rx="1" />
      <rect x="14" y="3" width="7" height="7" rx="1" />
      <rect x="3" y="14" width="7" height="7" rx="1" />
      <rect x="14" y="14" width="7" height="7" rx="1" />
    </svg>
  ),
  discover: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="11" cy="11" r="8" />
      <path d="M21 21l-4.35-4.35" />
      <path d="M11 8v6" />
      <path d="M8 11h6" />
    </svg>
  ),
  analytics: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M3 3v18h18" />
      <path d="M18 9l-5 5-4-4-3 3" />
    </svg>
  ),
  sun: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2v2" />
      <path d="M12 20v2" />
      <path d="M4.93 4.93l1.41 1.41" />
      <path d="M17.66 17.66l1.41 1.41" />
      <path d="M2 12h2" />
      <path d="M20 12h2" />
      <path d="M6.34 17.66l-1.41 1.41" />
      <path d="M19.07 4.93l-1.41 1.41" />
    </svg>
  ),
  moon: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" />
    </svg>
  ),
}

export default function Layout({ children }: LayoutProps) {
  const location = useLocation()
  const { theme, toggleTheme } = useTheme()

  const navItems = [
    { path: '/dashboard', label: 'Dashboard', icon: Icons.dashboard },
    { path: '/discover', label: 'Discover', icon: Icons.discover },
    { path: '/analytics', label: 'Analytics', icon: Icons.analytics },
  ]

  return (
    <div className="min-h-screen bg-background">
      {/* Navigation */}
      <nav className="glass sticky top-0 z-50 border-b border-border">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              {/* Logo */}
              <Link to="/" className="flex items-center gap-3 group">
                <div className="w-11 h-11 rounded-xl gradient-bee flex items-center justify-center shadow-bee group-hover:scale-105 transition-transform border-2 border-black/10">
                  <span className="text-black font-black text-xl">B</span>
                </div>
                <div className="hidden sm:block">
                  <h1 className="text-xl font-bold text-foreground tracking-tight">Blake Recruiting</h1>
                  <p className="text-xs text-muted-foreground font-medium -mt-0.5">PA/NP Talent Platform</p>
                </div>
              </Link>
              
              {/* Nav Items */}
              <div className="hidden md:flex items-center ml-10 space-x-1">
                {navItems.map((item) => {
                  const isActive = location.pathname === item.path || 
                    (item.path === '/dashboard' && location.pathname === '/')
                  return (
                    <Link
                      key={item.path}
                      to={item.path}
                      className={`
                        flex items-center gap-2.5 px-4 py-2.5 rounded-xl text-sm font-semibold transition-all duration-200
                        ${isActive 
                          ? 'gradient-bee text-black shadow-bee' 
                          : 'text-muted-foreground hover:text-foreground hover:bg-secondary'
                        }
                      `}
                    >
                      {item.icon}
                      {item.label}
                    </Link>
                  )
                })}
              </div>
            </div>

            {/* Right side */}
            <div className="flex items-center gap-3">
              {/* Theme Toggle */}
              <button
                onClick={toggleTheme}
                className="w-11 h-11 rounded-xl border-2 border-border bg-card hover:bg-secondary flex items-center justify-center text-foreground transition-all hover:border-primary"
                aria-label="Toggle theme"
              >
                {theme === 'light' ? Icons.moon : Icons.sun}
              </button>
              
              <div className="hidden sm:flex items-center gap-2 px-4 py-2 rounded-full bg-foreground text-primary text-sm font-semibold">
                <span className="w-2 h-2 rounded-full bg-primary animate-pulse-bee"></span>
                Online
              </div>
            </div>
          </div>
        </div>
      </nav>

      {/* Mobile Nav */}
      <div className="md:hidden fixed bottom-0 left-0 right-0 z-50 glass border-t border-border">
        <div className="flex justify-around py-2">
          {navItems.map((item) => {
            const isActive = location.pathname === item.path || 
              (item.path === '/dashboard' && location.pathname === '/')
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`
                  flex flex-col items-center gap-1 px-4 py-2 rounded-xl transition-all
                  ${isActive 
                    ? 'text-foreground' 
                    : 'text-muted-foreground'
                  }
                `}
              >
                <div className={isActive ? 'gradient-bee p-2 rounded-lg text-black' : 'p-2'}>
                  {item.icon}
                </div>
                <span className="text-xs font-semibold">{item.label}</span>
              </Link>
            )
          })}
          
          {/* Mobile theme toggle */}
          <button
            onClick={toggleTheme}
            className="flex flex-col items-center gap-1 px-4 py-2 rounded-xl text-muted-foreground"
          >
            <div className="p-2">
              {theme === 'light' ? Icons.moon : Icons.sun}
            </div>
            <span className="text-xs font-semibold">Theme</span>
          </button>
        </div>
      </div>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto py-8 px-4 sm:px-6 lg:px-8 pb-24 md:pb-8">
        {children}
      </main>

      {/* Background decoration */}
      <div className="fixed inset-0 -z-10 overflow-hidden pointer-events-none">
        <div className="absolute -top-40 -right-40 w-96 h-96 rounded-full bg-primary/10 blur-3xl"></div>
        <div className="absolute top-1/2 -left-40 w-80 h-80 rounded-full bg-accent/5 blur-3xl"></div>
        <div className="absolute -bottom-40 right-1/3 w-80 h-80 rounded-full bg-primary/10 blur-3xl"></div>
      </div>
    </div>
  )
}
