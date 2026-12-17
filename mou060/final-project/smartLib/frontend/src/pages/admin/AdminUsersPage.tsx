import { useEffect, useState } from 'react'
import { adminApi } from '../../api/adminApi'
import { EmptyState, ErrorState, PageHeader, Spinner, StatusBadge } from '../../components/UI'
import type { ApiError, Page, User } from '../../types'

export default function AdminUsersPage() {
  const [result, setResult] = useState<Page<User> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<ApiError | null>(null)

  const load = async (page = 0) => {
    setLoading(true)
    setError(null)
    try { setResult(await adminApi.users(page, 20)) } catch (caught) { setError(caught as ApiError) } finally { setLoading(false) }
  }
  useEffect(() => { void load() }, [])

  return (
    <div className="page">
      <PageHeader eyebrow="COMMUNITY / MEMBER DIRECTORY" title="Registered readers" description="Accounts registered with the SmartLib system." number="04" />
      {loading ? <Spinner /> : <ErrorState error={error} onRetry={() => load()} />}
      {!loading && !error && (result?.content.length ? (
        <div className="table-card"><table><thead><tr><th>READER</th><th>EMAIL ADDRESS</th><th>ACCESS</th><th>MEMBER SINCE</th></tr></thead><tbody>{result.content.map((user) => <tr key={user.id}><td><strong>{user.name}</strong><small>MEMBER / {String(user.id).padStart(4, '0')}</small></td><td>{user.email}</td><td><StatusBadge status={user.role} /></td><td><time dateTime={user.createdAt}>{new Date(user.createdAt).toLocaleDateString()}</time></td></tr>)}</tbody></table></div>
      ) : <EmptyState title="No users found" text="Registered members will appear here." />)}
      {result && result.totalPages > 1 && <div className="pagination">
        <button className="secondary-button" disabled={result.first} onClick={() => load(result.page - 1)}>PREVIOUS</button>
        <span>PAGE {String(result.page + 1).padStart(2, '0')} / {String(result.totalPages).padStart(2, '0')}</span>
        <button className="secondary-button" disabled={result.last} onClick={() => load(result.page + 1)}>NEXT</button>
      </div>}
    </div>
  )
}
