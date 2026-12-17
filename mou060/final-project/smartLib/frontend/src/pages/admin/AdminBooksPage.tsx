import { Edit3, RotateCcw, Search, Trash2 } from 'lucide-react'
import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { booksApi } from '../../api/booksApi'
import { EmptyState, ErrorState, PageHeader, Spinner, StatusBadge } from '../../components/UI'
import type { ApiError, Book, Page } from '../../types'

export default function AdminBooksPage() {
  const [query, setQuery] = useState('')
  const [appliedQuery, setAppliedQuery] = useState('')
  const [includeArchived, setIncludeArchived] = useState(false)
  const [result, setResult] = useState<Page<Book> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<ApiError | null>(null)
  const [notice, setNotice] = useState('')

  const load = useCallback(async (page = 0) => {
    setLoading(true)
    setError(null)
    try { setResult(await booksApi.list({ q: appliedQuery || undefined, includeArchived, page, size: 20 })) } catch (caught) { setError(caught as ApiError) } finally { setLoading(false) }
  }, [appliedQuery, includeArchived])
  useEffect(() => { void load() }, [load])

  const remove = async (book: Book) => {
    if (!window.confirm(`Delete or archive "${book.title}"?`)) return
    setError(null)
    try {
      const response = await booksApi.delete(book.id)
      setNotice(response.result === 'ARCHIVED' ? 'Book archived successfully.' : 'Book deleted successfully.')
      await load(result?.page || 0)
    } catch (caught) { setError(caught as ApiError) }
  }

  const restore = async (book: Book) => {
    try { await booksApi.restore(book.id); setNotice('Book restored successfully.'); await load() } catch (caught) { setError(caught as ApiError) }
  }

  return (
    <div className="page">
      <PageHeader eyebrow="COLLECTION / INVENTORY" title="Book management" description="Update the catalogue, monitor availability, and keep the shelves current." number="01" actions={<Link className="primary-button" to="/admin/books/new">ADD A BOOK</Link>} />
      {notice && <div className="success-state" role="status">{notice}</div>}
      <div className="catalogue-toolbar filter-panel admin-filter-panel">
        <form className="search-form" onSubmit={(e) => { e.preventDefault(); setAppliedQuery(query.trim()) }}>
          <Search size={18} /><input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search title or author..." aria-label="Search books" />
          <button className="search-submit" type="submit">SEARCH</button>
        </form>
        <label className="checkbox-filter"><input type="checkbox" checked={includeArchived} onChange={(e) => setIncludeArchived(e.target.checked)} /><span>Include archived</span></label>
      </div>
      {loading ? <Spinner /> : <ErrorState error={error} onRetry={() => load()} />}
      {!loading && !error && (result?.content.length ? (
        <>
          <div className="table-card">
            <table>
              <thead><tr><th>CATALOGUE ITEM</th><th>SUBJECT</th><th>ON SHELF</th><th>STATUS</th><th>ACTIONS</th></tr></thead>
              <tbody>
                {result.content.map((book) => (
                  <tr key={book.id}>
                    <td><strong>{book.title}</strong><small>{book.author}</small></td>
                    <td><span className="mono-data">{book.genre || 'Unclassified'}</span></td>
                    <td><span className="mono-data">{String(book.availableCopies).padStart(2, '0')} / {String(book.totalCopies).padStart(2, '0')}</span></td>
                    <td><StatusBadge status={book.archived ? 'Archived' : book.available ? 'Available' : 'Unavailable'} /></td>
                    <td>
                      <div className="row-actions">
                        {!book.archived && <Link className="icon-button" to={`/admin/books/${book.id}/edit`} aria-label={`Edit ${book.title}`}><Edit3 size={16} /></Link>}
                        {book.archived ? <button className="icon-button" onClick={() => restore(book)} aria-label={`Restore ${book.title}`}><RotateCcw size={16} /></button> : <button className="icon-button danger" onClick={() => remove(book)} aria-label={`Delete ${book.title}`}><Trash2 size={16} /></button>}
                      </div>
                    </td>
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
      ) : <EmptyState title="No books found" text="Add a book or change your search." />)}
    </div>
  )
}
