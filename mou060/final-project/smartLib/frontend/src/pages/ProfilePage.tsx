import { ArrowRight, BookOpen, CalendarDays, Clock3, LogOut, UserRound } from 'lucide-react'
import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { loansApi } from '../api/loansApi'
import { ErrorState, PageHeader, Spinner, StatusBadge } from '../components/UI'
import { useAuth } from '../context/AuthContext'
import type { ApiError, LoanStatus } from '../types'

export default function ProfilePage() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [summary, setSummary] = useState<{ active: number; overdue: number; returned: number } | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<ApiError | null>(null)

  const load = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const statuses: LoanStatus[] = ['ACTIVE', 'OVERDUE', 'RETURNED']
      const counts = await Promise.all(statuses.map((status) => loansApi.my(status, 0, 1)))
      setSummary({
        active: counts[0].totalElements,
        overdue: counts[1].totalElements,
        returned: counts[2].totalElements,
      })
    } catch (caught) {
      setError(caught as ApiError)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { void load() }, [load])

  const signOut = () => {
    logout()
    navigate('/login', { replace: true })
  }

  return (
    <div className="page">
      <PageHeader eyebrow="READER ACCOUNT / MEMBER FILE" title="Your library card." description="Your SmartLib account and borrowing snapshot." number="03" />
      {error && <ErrorState error={error} onRetry={load} />}
      <div className="profile-layout">
        <section className="profile-card">
          <div className="profile-avatar"><UserRound size={34} /></div>
          <p className="eyebrow">REGISTERED READER / {String(user?.id || 0).padStart(4, '0')}</p>
          <h2>{user?.name}</h2>
          <p className="profile-email">{user?.email}</p>
          <div className="profile-meta">
            <span>ACCOUNT TYPE</span><StatusBadge status={user?.role || 'USER'} />
          </div>
          <div className="profile-meta">
            <span>MEMBER SINCE</span><strong>{user?.createdAt ? new Date(user.createdAt).toLocaleDateString() : '—'}</strong>
          </div>
          <button className="secondary-button profile-signout" onClick={signOut}><LogOut size={16} /> SIGN OUT</button>
        </section>
        <section className="profile-activity">
          <div className="section-heading">
            <div><p className="eyebrow">CIRCULATION / SNAPSHOT</p><h2>Your reading activity</h2></div>
            <Link className="text-link" to="/loans">ALL LOANS <ArrowRight size={16} /></Link>
          </div>
          {loading ? <Spinner label="Loading account activity..." /> : summary && (
            <div className="profile-stats">
              <article className="profile-stat profile-stat-lime"><BookOpen size={20} /><strong>{summary.active}</strong><span>ACTIVE LOANS</span></article>
              <article className="profile-stat profile-stat-orange"><Clock3 size={20} /><strong>{summary.overdue}</strong><span>OVERDUE</span></article>
              <article className="profile-stat profile-stat-blue"><CalendarDays size={20} /><strong>{summary.returned}</strong><span>RETURNED</span></article>
            </div>
          )}
          <div className="profile-note">
            <span className="profile-note-index">01</span>
            <div><strong>YOUR NEXT CHAPTER IS WAITING.</strong><p>Browse books currently on the shelf and borrow your next read.</p></div>
            <Link to="/catalogue" aria-label="Browse catalogue"><ArrowRight size={20} /></Link>
          </div>
        </section>
      </div>
    </div>
  )
}
