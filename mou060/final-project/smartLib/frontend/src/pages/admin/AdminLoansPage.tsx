import { useCallback, useEffect, useState } from 'react'
import { loansApi } from '../../api/loansApi'
import { EmptyState, ErrorState, PageHeader, Spinner, StatusBadge } from '../../components/UI'
import type { ApiError, Loan, LoanStatus, Page } from '../../types'

export default function AdminLoansPage() {
  const [status, setStatus] = useState<LoanStatus | ''>('')
  const [result, setResult] = useState<Page<Loan> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<ApiError | null>(null)
  const [returning, setReturning] = useState<number | null>(null)

  const load = useCallback(async (page = 0) => {
    setLoading(true)
    setError(null)
    try { setResult(await loansApi.all(status || undefined, page, 20)) } catch (caught) { setError(caught as ApiError) } finally { setLoading(false) }
  }, [status])
  useEffect(() => { void load() }, [load])

  const returnLoan = async (id: number) => {
    const loan = result?.content.find((item) => item.id === id)
    if (!loan || !window.confirm(`Record the return of "${loan.bookTitle}" from ${loan.userName}?`)) return
    setReturning(id)
    setError(null)
    try { await loansApi.returnLoan(id); await load(result?.page || 0) } catch (caught) { setError(caught as ApiError) } finally { setReturning(null) }
  }

  return (
    <div className="page">
      <PageHeader eyebrow="CIRCULATION / LOAN REGISTER" title="Loan records" description="Review borrower activity and record books returned to the library." number="03" actions={<label className="filter-field status-filter"><span>STATUS</span><select value={status} onChange={(e) => setStatus(e.target.value as LoanStatus | '')}><option value="">All statuses</option><option value="ACTIVE">Active</option><option value="OVERDUE">Overdue</option><option value="RETURNED">Returned</option></select></label>} />
      {loading ? <Spinner /> : <ErrorState error={error} onRetry={() => load()} />}
      {!loading && !error && (result?.content.length ? (
        <div className="table-card"><table><thead><tr><th>READER</th><th>BOOK / COPY</th><th>CHECKED OUT</th><th>RETURN BY</th><th>STATUS</th><th>ACTION</th></tr></thead>
          <tbody>{result.content.map((loan) => <tr key={loan.id}><td><strong>{loan.userName}</strong><small>{loan.userEmail}</small></td><td><strong>{loan.bookTitle}</strong><small>{loan.bookAuthor}</small></td><td><time dateTime={loan.borrowedAt}>{new Date(loan.borrowedAt).toLocaleDateString()}</time></td><td><time dateTime={loan.dueAt}>{new Date(loan.dueAt).toLocaleDateString()}</time></td><td><StatusBadge status={loan.status} /></td><td>{loan.status !== 'RETURNED' && <button className="secondary-button" disabled={returning === loan.id} onClick={() => returnLoan(loan.id)}>{returning === loan.id ? 'PROCESSING...' : 'PROCESS RETURN'}</button>}</td></tr>)}</tbody>
        </table></div>
      ) : <EmptyState title="No loan records" text="Loan activity will appear here." />)}
      {result && result.totalPages > 1 && <div className="pagination">
        <button className="secondary-button" disabled={result.first} onClick={() => load(result.page - 1)}>PREVIOUS</button>
        <span>PAGE {String(result.page + 1).padStart(2, '0')} / {String(result.totalPages).padStart(2, '0')}</span>
        <button className="secondary-button" disabled={result.last} onClick={() => load(result.page + 1)}>NEXT</button>
      </div>}
    </div>
  )
}
