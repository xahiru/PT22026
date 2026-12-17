import { useCallback, useEffect, useState } from 'react'
import { ArrowRight } from 'lucide-react'
import { Link } from 'react-router-dom'
import { loansApi } from '../api/loansApi'
import { EmptyState, ErrorState, PageHeader, Spinner, StatusBadge } from '../components/UI'
import type { ApiError, Loan, LoanStatus, Page } from '../types'

export default function LoansPage({ history = false }: { history?: boolean }) {
  const [status, setStatus] = useState<LoanStatus | ''>('')
  const [result, setResult] = useState<Page<Loan> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<ApiError | null>(null)
  const [returning, setReturning] = useState<number | null>(null)

  const load = useCallback(async (page = 0) => {
    setLoading(true)
    setError(null)
    try {
      setResult(await loansApi.my(status || undefined, page, 20))
    } catch (caught) { setError(caught as ApiError) } finally { setLoading(false) }
  }, [status])

  useEffect(() => { void load() }, [load])

  const returnBook = async (loanId: number) => {
    setReturning(loanId)
    setError(null)
    try { await loansApi.returnLoan(loanId); await load(result?.page || 0) } catch (caught) { setError(caught as ApiError) } finally { setReturning(null) }
  }

  return (
    <div className="page">
      <PageHeader
        eyebrow={history ? 'YOUR READING RECORD / 02' : 'YOUR READING RECORD / 01'}
        title={history ? 'Borrowing history' : 'My borrowed books'}
        description={history ? 'A record of books you have returned to the library.' : 'Keep an eye on what you are reading and when it is due.'}
        number={history ? '02' : '01'}
        actions={<label className="filter-field status-filter"><span>STATUS</span><select value={status} onChange={(e) => setStatus(e.target.value as LoanStatus | '')} aria-label="Filter loans">
          <option value="">All statuses</option>
          {!history && <><option value="ACTIVE">Active</option><option value="OVERDUE">Overdue</option></>}
          <option value="RETURNED">Returned</option>
        </select></label>}
      />
      {loading ? <Spinner /> : <ErrorState error={error} onRetry={() => load()} />}
      {!loading && !error && (result?.content.length ? (
        <>
          <div className="table-card">
            <table>
              <thead><tr><th>BOOK / READER COPY</th><th>CHECKED OUT</th><th>RETURN BY</th><th>STATUS</th>{!history && <th>Action</th>}</tr></thead>
              <tbody>
                {result.content.map((loan) => (
                  <tr key={loan.id}>
                    <td><strong>{loan.bookTitle}</strong><small>{loan.bookAuthor} / LOAN {String(loan.id).padStart(4, '0')}</small></td>
                    <td><time dateTime={loan.borrowedAt}>{new Date(loan.borrowedAt).toLocaleDateString()}</time></td>
                    <td><time dateTime={loan.dueAt}>{new Date(loan.dueAt).toLocaleDateString()}</time></td>
                    <td><StatusBadge status={loan.status} /></td>
                    {!history && <td>{loan.status !== 'RETURNED' && <button className="secondary-button" disabled={returning === loan.id} onClick={() => returnBook(loan.id)}>{returning === loan.id ? 'RETURNING...' : 'RETURN BOOK'}</button>}</td>}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {result.totalPages > 1 && <div className="pagination">
            <button className="secondary-button" disabled={result.first} onClick={() => load(result.page - 1)}>PREVIOUS</button>
            <span>PAGE {String(result.page + 1).padStart(2, '0')} / {String(result.totalPages).padStart(2, '0')}</span>
            <button className="secondary-button" disabled={result.last} onClick={() => load(result.page + 1)}>NEXT</button>
          </div>}
        </>
      ) : <EmptyState title={history ? 'No borrowing history' : 'Nothing borrowed'} text={history ? 'Returned books will appear here.' : 'Browse the catalogue to borrow a book.'} />)}
      {!history && <Link className="inline-cta" to="/catalogue">FIND YOUR NEXT BOOK <ArrowRight size={16} /></Link>}
    </div>
  )
}
