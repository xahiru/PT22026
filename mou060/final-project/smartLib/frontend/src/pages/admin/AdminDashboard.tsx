import { BookCopy, CircleCheck, Clock3, Library, Users } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { adminApi } from '../../api/adminApi'
import { ErrorState, PageHeader, Spinner } from '../../components/UI'
import type { ApiError, DashboardSummary } from '../../types'

export default function AdminDashboard() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<ApiError | null>(null)

  const load = async () => {
    setLoading(true)
    setError(null)
    try { setSummary(await adminApi.dashboard()) } catch (caught) { setError(caught as ApiError) } finally { setLoading(false) }
  }

  useEffect(() => { void load() }, [])

  if (loading) return <Spinner label="Loading dashboard..." />
  if (error) return <ErrorState error={error} onRetry={load} />
  if (!summary) return null

  const cards = [
    { label: 'TOTAL TITLES', value: summary.totalBooks, icon: Library, tone: 'orange', index: '01' },
    { label: 'COPIES AVAILABLE', value: summary.availableCopies, icon: CircleCheck, tone: 'lime', index: '02' },
    { label: 'ACTIVE LOANS', value: summary.activeLoans, icon: BookCopy, tone: 'blue', index: '03' },
    { label: 'OVERDUE LOANS', value: summary.overdueLoans, icon: Clock3, tone: 'black', index: '04' },
    { label: 'REGISTERED READERS', value: summary.registeredUsers, icon: Users, tone: 'cream', index: '05' },
  ]

  return (
    <div className="page">
      <PageHeader eyebrow="LIBRARY OFFICE / CONTROL ROOM" title="The daily ledger." description="A live reading of the collection and its circulation." number="00" actions={<Link className="primary-button" to="/admin/books/new">ADD A BOOK <Library size={16} /></Link>} />
      <div className="stat-grid">
        {cards.map(({ label, value, icon: Icon, tone, index }) => (
          <article className={`stat-card stat-${tone}`} key={label}>
            <div className="stat-card-top"><span>{index} / SYSTEM</span><Icon size={19} /></div>
            <div><strong>{value.toLocaleString()}</strong><span>{label}</span></div>
          </article>
        ))}
      </div>
      <section className="dashboard-grid">
        <article className="panel panel-cream">
          <div className="panel-title"><span className="panel-number">01</span><div><p className="eyebrow">COLLECTION STATUS</p><h2>On the shelf.</h2></div></div>
          <div className="copy-progress">
            <div className="progress-label"><span>AVAILABLE COPIES</span><strong>{summary.availableCopies} / {summary.totalCopies}</strong></div>
            <div className="progress-track"><span style={{ width: `${summary.totalCopies ? (summary.availableCopies / summary.totalCopies) * 100 : 0}%` }} /></div>
          </div>
          <div className="health-list">
            <div><span>Available titles</span><strong>{summary.availableBooks}</strong></div>
            <div><span>Total titles</span><strong>{summary.totalBooks}</strong></div>
            <div><span>Active loans</span><strong>{summary.activeLoans}</strong></div>
          </div>
        </article>
        <article className="panel panel-black">
          <div className="panel-title"><span className="panel-number">02</span><div><p className="eyebrow">GO TO WORK</p><h2>Quick actions.</h2></div></div>
          <div className="quick-actions">
            <Link to="/admin/books"><Library size={18} /><span><strong>MANAGE BOOKS</strong><small>Search, edit, archive or restore</small></span></Link>
            <Link to="/admin/loans"><BookCopy size={18} /><span><strong>MANAGE LOANS</strong><small>Review circulation and returns</small></span></Link>
            <Link to="/admin/users"><Users size={18} /><span><strong>REGISTERED READERS</strong><small>View library accounts</small></span></Link>
          </div>
        </article>
      </section>
    </div>
  )
}
