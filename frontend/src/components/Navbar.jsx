import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'

const linkClass = ({ isActive }) =>
  `rounded-md px-3 py-2 text-sm font-medium transition ${
    isActive ? 'bg-white/15 text-white' : 'text-indigo-100 hover:bg-white/10 hover:text-white'
  }`

export default function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  return (
    <header className="bg-gradient-to-r from-indigo-700 via-violet-700 to-fuchsia-700 shadow">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6">
        <NavLink to="/" className="flex items-center gap-2 text-lg font-bold text-white">
          <span aria-hidden>🎟️</span> TicketNest
        </NavLink>
        {user && (
          <nav className="flex flex-wrap items-center gap-1">
            <NavLink to="/" end className={linkClass}>Events</NavLink>
            <NavLink to="/bookings" className={linkClass}>My Bookings</NavLink>
            {user.is_admin && <NavLink to="/admin" className={linkClass}>Admin</NavLink>}
            <span className="ml-2 hidden text-sm text-indigo-100 sm:inline">Hi, {user.name.split(' ')[0]}</span>
            <button
              onClick={() => { logout(); navigate('/login') }}
              className="ml-2 rounded-md bg-white/15 px-3 py-2 text-sm font-medium text-white hover:bg-white/25"
            >
              Log out
            </button>
          </nav>
        )}
      </div>
    </header>
  )
}
