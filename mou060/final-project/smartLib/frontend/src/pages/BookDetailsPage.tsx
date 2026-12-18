import { ArrowLeft, CalendarDays, Sparkles } from 'lucide-react'
import { useCallback, useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { booksApi } from '../api/booksApi'
import { loansApi } from '../api/loansApi'
import { BookCover, ErrorState, Spinner, StatusBadge } from '../components/UI'
import type { ApiError, Book } from '../types'

export default function BookDetailsPage() {
  const { id } = useParams()
  const [book, setBook] = useState<Book | null>(null)
  const [loading, setLoading] = useState(true)
  const [borrowing, setBorrowing] = useState(false)
  const [error, setError] = useState<ApiError | null>(null)
  const [success, setSuccess] = useState('')

  const load = useCallback(async () => {
    setLoading(true)
    setError(null)
    try { setBook(await booksApi.get(Number(id))) } catch (caught) { setError(caught as ApiError) } finally { setLoading(false) }
  }, [id])

  useEffect(() => { void load() }, [load])

  const borrow = async () => {
    if (!book) return
    setBorrowing(true)
    setError(null)
    setSuccess('')
    try {
      await loansApi.borrow(book.id)
      setSuccess('Book borrowed successfully.')
      await load()
    } catch (caught) { setError(caught as ApiError) } finally { setBorrowing(false) }
  }

  if (loading) return <Spinner label="Loading book..." />
  if (error && !book) return <div className="page"><ErrorState error={error} onRetry={load} /></div>
  if (!book) return null

  return (
    <div className="page">
      <Link className="back-link" to="/catalogue"><ArrowLeft size={16} /> Back to catalogue</Link>
      {error && <ErrorState error={error} />}
      {success && <div className="success-state" role="status">{success}</div>}
      <article className="book-details">
        <div className="detail-cover-wrap"><BookCover title={book.title} author={book.author} genre={book.genre} isbn={book.isbn} id={book.id} size="detail" /><span className="cover-caption">SMARTLIB COLLECTION / {String(book.id).padStart(4, '0')}</span></div>
        <div className="detail-body">
          <p className="eyebrow">BOOK FILE / {book.genre || 'UNCLASSIFIED'}</p>
          <h1>{book.title}</h1>
          <p className="detail-author">by {book.author}</p>
          <div className="detail-info">
            <div><small>ON THE SHELF</small><strong>{book.availableCopies} / {book.totalCopies}</strong></div>
            {book.publicationYear && <div><small>EDITION YEAR</small><strong>{book.publicationYear}</strong></div>}
            {book.isbn && <div><small>ISBN</small><strong>{book.isbn}</strong></div>}
          </div>
          {book.predictedGenre && book.predictedGenreConfidence != null && (
            <div className="prediction-result">
              <Sparkles size={18} />
              <span>
                <strong>AI genre suggestion: {book.predictedGenre}</strong>
                <small>Based on the title and description. Model confidence: {Math.round(book.predictedGenreConfidence * 100)}% (not a calibrated probability). This is a genre suggestion, not a reading recommendation.</small>
              </span>
            </div>
          )}
          <div className="description-block"><p className="eyebrow">ABOUT THIS BOOK</p><p className="description">{book.description || 'No description has been added for this book.'}</p></div>
          <div className="detail-actions">
            <StatusBadge status={book.available ? 'Available' : 'Unavailable'} />
            <button className="primary-button" onClick={borrow} disabled={!book.available || borrowing}>
              <CalendarDays size={18} /> {borrowing ? 'Borrowing...' : 'Borrow book'}
            </button>
          </div>
        </div>
      </article>
    </div>
  )
}
