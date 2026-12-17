import { ArrowDownRight, ArrowRight, Search } from 'lucide-react'
import { useEffect, useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { booksApi } from '../api/booksApi'
import BookCard from '../components/BookCard'
import { EmptyState, ErrorState, Spinner } from '../components/UI'
import { useAuth } from '../context/AuthContext'
import type { ApiError, Book } from '../types'

export default function HomePage() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [query, setQuery] = useState('')
  const [books, setBooks] = useState<Book[]>([])
  const [genres, setGenres] = useState<string[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<ApiError | null>(null)

  const load = async () => {
    setLoading(true)
    setError(null)
    try {
      const [bookPage, genreList] = await Promise.all([booksApi.list({ size: 8 }), booksApi.genres()])
      setBooks(bookPage.content)
      setGenres(genreList)
    } catch (caught) {
      setError(caught as ApiError)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { void load() }, [])

  const search = (event: FormEvent) => {
    event.preventDefault()
    navigate(`/catalogue?q=${encodeURIComponent(query.trim())}`)
  }

  return (
    <div className="page home-page">
      <section className="welcome-panel">
        <div className="welcome-copy">
          <p className="eyebrow">CAMPUS LIBRARY / READER NO. {String(user?.id || 1).padStart(3, '0')}</p>
          <h1>Good books.<br /><span>New directions.</span></h1>
          <p>Welcome back, {user?.name.split(' ')[0]}. Find a story, follow a question, or learn something unexpected.</p>
          <form className="search-form hero-search" onSubmit={search}>
            <Search size={20} />
            <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search by title or author" aria-label="Search books" />
            <button type="submit">FIND A BOOK <ArrowRight size={16} /></button>
          </form>
        </div>
        <div className="welcome-art" aria-hidden="true">
          <span className="hero-art-index">SL<br />01</span>
          <span className="hero-art-circle" />
          <span className="hero-art-square" />
          <span className="hero-art-line" />
          <div className="hero-art-copy"><span>THE NEXT<br />CHAPTER</span><ArrowDownRight size={48} /></div>
          <span className="hero-art-caption">READ / THINK / REPEAT</span>
        </div>
      </section>

      {genres.length > 0 && (
        <section className="section">
          <div className="section-heading">
            <div><p className="eyebrow">01 / FIND YOUR SUBJECT</p><h2>Browse the shelves</h2></div>
            <Link className="text-link" to="/catalogue">ALL CATEGORIES <ArrowRight size={16} /></Link>
          </div>
          <div className="genre-grid">
            {genres.map((genre) => (
              <Link key={genre} to={`/catalogue?genre=${encodeURIComponent(genre)}`} className="genre-chip">
                {genre}<ArrowRight size={15} />
              </Link>
            ))}
          </div>
        </section>
      )}

      <section className="section">
        <div className="section-heading">
          <div><p className="eyebrow">02 / FROM THE COLLECTION</p><h2>Start somewhere</h2></div>
          <Link className="text-link" to="/catalogue">EXPLORE ALL BOOKS <ArrowRight size={16} /></Link>
        </div>
        {loading ? <Spinner /> : <ErrorState error={error} onRetry={load} />}
        {!loading && !error && (books.length ? (
          <div className="book-grid">{books.map((book) => <div className="book-grid-item" key={book.id}><BookCard book={book} /></div>)}</div>
        ) : <EmptyState title="No books yet" text="The catalogue is empty. Check back soon." />)}
      </section>
    </div>
  )
}
