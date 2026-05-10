import { Link, useLocation, useNavigate } from 'react-router-dom'
import { Home, Zap, Layers, FileText, LogOut } from 'lucide-react'

export function Layout({ children }: { children: React.ReactNode }) {
  const location = useLocation()
  const navigate = useNavigate()
  const isLoginPage = location.pathname === '/login'

  const handleLogout = () => {
    localStorage.removeItem('token')
    window.location.href = '/login'
  }

  if (isLoginPage) {
    return <>{children}</>
  }

  const navItems = [
    { icon: Home, label: 'Dashboard', path: '/' },
    { icon: Zap, label: 'Devices', path: '/devices' },
    { icon: Layers, label: 'Templates', path: '/templates' },
    { icon: FileText, label: 'Jobs', path: '/jobs' },
  ]

  const isActive = (path: string) => location.pathname === path

  return (
    <div className="flex h-screen bg-gray-50">
      <div className="w-64 bg-white border-r border-gray-200">
        <div className="p-6 border-b border-gray-200">
          <h2 className="text-xl font-bold text-gray-900">ZTP Platform</h2>
        </div>

        <nav className="flex-1 p-4">
          <ul className="space-y-2">
            {navItems.map((item) => {
              const Icon = item.icon
              return (
                <li key={item.path}>
                  <button
                    onClick={() => {
                      alert('Clicked ' + item.label)
                      console.log('Clicked:', item.path)
                      navigate(item.path)
                    }}
                    className={`w-full flex items-center gap-3 px-4 py-2 rounded-lg transition cursor-pointer text-left border-0 bg-transparent ${
                      isActive(item.path)
                        ? 'bg-blue-50 text-blue-600 font-semibold'
                        : 'text-gray-600 hover:bg-gray-50'
                    }`}
                  >
                    <Icon size={20} />
                    {item.label}
                  </button>
                </li>
              )
            })}
          </ul>
        </nav>

        <div className="p-4 border-t border-gray-200">
          <button
            onClick={handleLogout}
            className="w-full flex items-center gap-3 px-4 py-2 text-gray-600 hover:bg-gray-50 rounded-lg transition"
          >
            <LogOut size={20} />
            Logout
          </button>
        </div>
      </div>

      <div className="flex-1 overflow-auto">
        <div className="p-8">
          {children}
        </div>
      </div>
    </div>
  )
}
