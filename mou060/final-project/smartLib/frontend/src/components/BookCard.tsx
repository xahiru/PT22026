import { ArrowRight } from 'lucide-react'
import { Link } from 'react-router-dom'
import type { Book } from '../types'
import { BookCover, StatusBadge } from './UI'

export default function BookCard({ book }: { book: Book }) {
  return (
    <article className="book-card">
      <BookCover title={book.title} author={book.author} genre={book.genre} isbn={book.isbn} id={book.id} />
      <div className="book-card-body">
        <p className="book-genre-label">{book.genre || 'UNCLASSIFIED'}</p>
        <h3>{book.title}</h3>
        <p className="book-author">{book.author}</p>
        {book.predictedGenre && book.predictedGenreConfidence != null && (
          <div className="book-prediction">
            <span>AI genre suggestion: <strong>{book.predictedGenre}</strong></span>
            <small>Model confidence: {Math.round(book.predictedGenreConfidence * 100)}% (not a calibrated probability)</small>
          </div>
        )}
        <div className="book-card-meta">
          <StatusBadge status={book.available ? 'Available' : 'Unavailable'} />
          <Link className="book-view-link" to={`/books/${book.id}`} aria-label={`View ${book.title}`}>
            DETAILS <ArrowRight size={15} />
          </Link>
        </div>
        <span className="book-copy-count">{book.availableCopies} / {book.totalCopies} COPIES ON SHELF</span>
      </div>
    </article>
  )
}
