import { Search } from 'lucide-react'
import { useCallback, useEffect, useRef, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { booksApi } from '../api/booksApi'
import BookCard from '../components/BookCard'
import { EmptyState, ErrorState, PageHeader, Spinner } from '../components/UI'
import type { ApiError, Book, Page } from '../types'

export default function CataloguePage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const initialQuery = searchParams.get('q') || ''
  const initialGenre = searchParams.get('genre') || ''
  const [query, setQuery] = useState(initialQuery)
  const [appliedQuery, setAppliedQuery] = useState(initialQuery)
  const [genre, setGenre] = useState(initialGenre)
  const [genres, setGenres] = useState<string[]>([])
  const genreCache = useRef<string[]>([])
  const [availableOnly, setAvailableOnly] = useState(false)
  const [sort, setSort] = useState(searchParams.get('sort') || 'title,asc')
  const [result, setResult] = useState<Page<Book> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<ApiError | null>(null)

  const load = useCallback(async (page = 0) => {
    setLoading(true)
    setError(null)
    try {
      const [pageResult, genreResult] = await Promise.all([
        booksApi.list({ q: appliedQuery || undefined, genre: genre || undefined, available: availableOnly || undefined, sort, page, size: 12 }),
        genreCache.current.length ? Promise.resolve(genreCache.current) : booksApi.genres(),
      ])
      setResult(pageResult)
      if (!genreCache.current.length) {
        genreCache.current = genreResult
        setGenres(genreCache.current)
      }
    } catch (caught) {
      setError(caught as ApiError)
    } finally {
      setLoading(false)
    }
  }, [appliedQuery, genre, availableOnly, sort])

  useEffect(() => { void load() }, [load])

  const applyQuery = () => {
    const nextQuery = query.trim()
    const next = new URLSearchParams()
    if (nextQuery) next.set('q', nextQuery)
    if (genre) next.set('genre', genre)
    if (sort !== 'title,asc') next.set('sort', sort)
    setSearchParams(next)
    setAppliedQuery(nextQuery)
  }

  return (
    <div className="page">
      <PageHeader eyebrow="THE OPEN SHELVES / 01" title="Book catalogue" description="Search the collection by title or author, then filter your way to a good read." number="01" />
      <div className="catalogue-toolbar filter-panel">
        <form className="search-form" onSubmit={(e) => { e.preventDefault(); applyQuery() }}>
          <Search size={18} />
          <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Title or author..." aria-label="Search title or author" />
          <button className="search-submit" type="submit">SEARCH</button>
        </form>
        <div className="filter-field">
          <label htmlFor="genre-filter">GENRE</label>
          <select id="genre-filter" value={genre} onChange={(e) => setGenre(e.target.value)} aria-label="Filter by genre">
            <option value="">All genres</option>
            {genres.map((item) => <option key={item} value={item}>{item}</option>)}
          </select>
        </div>
        <div className="filter-field">
          <label htmlFor="sort-books">SORT BY</label>
          <select id="sort-books" value={sort} onChange={(e) => setSort(e.target.value)} aria-label="Sort books">
            <option value="title,asc">Title A–Z</option>
            <option value="title,desc">Title Z–A</option>
            <option value="author,asc">Author A–Z</option>
            <option value="publicationYear,desc">Newest publication</option>
          </select>
        </div>
        <label className="checkbox-filter">
          <input type="checkbox" checked={availableOnly} onChange={(e) => setAvailableOnly(e.target.checked)} />
          <span>Available only</span>
        </label>
      </div>
      {loading ? <Spinner /> : <ErrorState error={error} onRetry={() => load()} />}
      {!loading && !error && (result?.content.length ? (
        <>
          <p className="result-count"><span>{String(result.totalElements).padStart(2, '0')}</span> TITLES FOUND</p>
          <div className="book-grid">{result.content.map((book) => <BookCard key={book.id} book={book} />)}</div>
          {result.totalPages > 1 && (
            <div className="pagination">
              <button className="secondary-button" disabled={result.first} onClick={() => load(result.page - 1)}>PREVIOUS</button>
              <span>PAGE {String(result.page + 1).padStart(2, '0')} / {String(result.totalPages).padStart(2, '0')}</span>
              <button className="secondary-button" disabled={result.last} onClick={() => load(result.page + 1)}>NEXT</button>
            </div>
          )}
        </>
      ) : <EmptyState title="No books found" text="Try changing your search or filters." />)}
    </div>
  )
}
