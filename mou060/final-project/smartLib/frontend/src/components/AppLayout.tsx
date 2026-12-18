import { BookOpen, LayoutDashboard, Library, LogOut, Menu, ReceiptText, ShieldCheck, UserRound, Users, X } from 'lucide-react'
import { useState } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function AppLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [menuOpen, setMenuOpen] = useState(false)
  const admin = user?.role === 'ADMIN'

  const signOut = () => {
    logout()
    navigate('/login')
  }

  const links = admin
    ? [
        { to: '/admin', label: 'Dashboard', icon: LayoutDashboard },
        { to: '/admin/books', label: 'Books', icon: Library },
        { to: '/admin/loans', label: 'Loans', icon: ReceiptText },
        { to: '/admin/users', label: 'Users', icon: Users },
      ]
    : [
        { to: '/', label: 'Home', icon: BookOpen },
        { to: '/catalogue', label: 'Catalogue', icon: Library },
        { to: '/loans', label: 'My Loans', icon: ReceiptText },
        { to: '/history', label: 'History', icon: ShieldCheck },
        { to: '/profile', label: 'My profile', icon: UserRound },
      ]

  return (
    <div className="app-shell">
      {menuOpen && <button className="nav-backdrop" aria-label="Close navigation" onClick={() => setMenuOpen(false)} />}
      <aside className={`sidebar${menuOpen ? ' sidebar-open' : ''}`}>
        <NavLink className="brand" to={admin ? '/admin' : '/'} onClick={() => setMenuOpen(false)}>
          <span className="brand-mark"><BookOpen size={22} /></span>
          <span className="brand-word">SMART<span>LIB</span></span>
        </NavLink>
        <div className="sidebar-rule" />
        <p className="sidebar-label">{admin ? 'LIBRARY OFFICE' : 'YOUR READING ROOM'}</p>
        <nav className="main-nav" aria-label="Main navigation">
          {links.map(({ to, label, icon: Icon }, index) => (
            <NavLink key={to} to={to} end={to === '/' || to === '/admin'} onClick={() => setMenuOpen(false)}>
              <span className="nav-index">{String(index + 1).padStart(2, '0')}</span>
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <span className="sidebar-status"><i /> {admin ? 'ADMIN CONSOLE' : 'MEMBER ACCESS'}</span>
          <span className="sidebar-edition">INTELLIGENT LIBRARY<br />SYSTEM / EST. 2025</span>
        </div>
      </aside>
      <div className="shell-main">
        <header className="topbar">
          <button className="menu-button" aria-label="Toggle navigation" aria-expanded={menuOpen} onClick={() => setMenuOpen(!menuOpen)}>
            {menuOpen ? <X /> : <Menu />}
          </button>
          <div className="topbar-kicker"><span>SMARTLIB</span><i /> {admin ? 'ADMINISTRATION' : 'CAMPUS LIBRARY'}</div>
          <div className="account">
            <span className="account-avatar" aria-hidden="true">{user?.name.trim().charAt(0).toUpperCase()}</span>
            <div className="account-name">
              <strong>{user?.name}</strong>
              <small>{admin ? 'LIBRARY ADMIN' : 'READER ACCOUNT'}</small>
            </div>
            <button className="icon-button" aria-label="Sign out" onClick={signOut}><LogOut size={17} /></button>
          </div>
        </header>
        <main className="main-content"><Outlet /></main>
        <footer className="site-footer">
          <span>SMARTLIB / INTELLIGENT LIBRARY SYSTEM</span>
          <span>DISCOVER SOMETHING GOOD.</span>
        </footer>
      </div>
    </div>
  )
}
