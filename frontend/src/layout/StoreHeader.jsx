import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'

function StoreHeader() {
  const { user } = useAuth()

  return (
    <header className="sticky top-0 z-50 border-b border-slate-200 bg-white/95 backdrop-blur">
      <nav className="mx-auto flex h-16 max-w-7xl items-center justify-between px-5 sm:px-8">
        <Link to="/" className="text-xl font-bold tracking-tight text-slate-900">
          Shop<span className="text-blue-600">Sphere</span>
        </Link>

        <div className="flex items-center gap-3">
          {user ? (
            <>
              <span className="hidden text-sm text-slate-600 sm:inline">
                Hi, {user.full_name}
              </span>
              {user.role === 'admin' && (
                <Link
                  to="/admin"
                  className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-blue-700"
                >
                  Admin Panel
                </Link>
              )}
            </>
          ) : (
            <>
              <Link
                to="/register"
                className="rounded-lg px-3 py-2 text-sm font-semibold text-slate-700 transition hover:text-blue-600"
              >
                Register
              </Link>
              <Link
                to="/login"
                className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-blue-700"
              >
                Login
              </Link>
            </>
          )}
        </div>
      </nav>
    </header>
  )
}

export default StoreHeader
