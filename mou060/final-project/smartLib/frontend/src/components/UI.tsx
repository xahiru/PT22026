import { AlertCircle, BookOpen, LoaderCircle } from 'lucide-react'
import { useEffect, useState, type ReactNode } from 'react'
import type { ApiError } from '../types'

export function SectionLabel({ children }: { children: ReactNode }) {
  return <p className="eyebrow">{children}</p>
}

export function PageHeader({
  eyebrow,
  title,
  description,
  number,
  actions,
}: {
  eyebrow: string
  title: string
  description?: string
  number?: string
  actions?: ReactNode
}) {
  return (
    <header className="page-heading">
      <div className="page-heading-copy">
        <SectionLabel>{eyebrow}</SectionLabel>
        <h1>{title}</h1>
        {description && <p className="page-description">{description}</p>}
      </div>
      {number && <span className="page-number" aria-hidden="true">{number}</span>}
      {actions && <div className="page-heading-actions">{actions}</div>}
    </header>
  )
}

export function BookCover({
  title,
  author,
  genre,
  isbn,
  id = 0,
  size = 'card',
}: {
  title: string
  author?: string
  genre?: string
  isbn?: string
  id?: number
  size?: 'card' | 'detail'
}) {
  const tone = (id + (genre?.length || 0)) % 5
  const normalizedIsbn = isbn?.replace(/[^0-9X]/gi, '').toUpperCase()
  const isbnCoverUrl = normalizedIsbn && (/^\d{13}$/.test(normalizedIsbn) || /^\d{9}[\dX]$/.test(normalizedIsbn))
    ? `https://covers.openlibrary.org/b/isbn/${normalizedIsbn}-L.jpg?default=false`
    : undefined
  const [coverUrl, setCoverUrl] = useState(isbnCoverUrl)
  const [imageFailed, setImageFailed] = useState(false)
  const [fallbackKey, setFallbackKey] = useState<string | null>(null)
  const lookupKey = JSON.stringify([isbnCoverUrl, title, author || ''])
  const shouldLookupByTitle = !isbnCoverUrl || fallbackKey === lookupKey

  useEffect(() => {
    setImageFailed(false)
    setCoverUrl(shouldLookupByTitle ? undefined : isbnCoverUrl)
    if (!shouldLookupByTitle) return

    const controller = new AbortController()
    const params = new URLSearchParams({ title, fields: 'cover_i', limit: '1' })
    if (author) params.set('author', author)

    fetch(`https://openlibrary.org/search.json?${params}`, {
      signal: controller.signal,
      headers: { Accept: 'application/json' },
    })
      .then(async (response) => {
        if (!response.ok) return
        const data: unknown = await response.json()
        if (!data || typeof data !== 'object' || !('docs' in data) || !Array.isArray(data.docs)) return
        const match = data.docs.find((document): document is { cover_i: number } =>
          typeof document === 'object'
          && document !== null
          && 'cover_i' in document
          && typeof document.cover_i === 'number'
          && Number.isSafeInteger(document.cover_i)
          && document.cover_i > 0,
        )
        if (match && !controller.signal.aborted) {
          setCoverUrl(`https://covers.openlibrary.org/b/id/${match.cover_i}-L.jpg?default=false`)
        }
      })
      .catch(() => {
        if (!controller.signal.aborted) setImageFailed(true)
      })

    return () => controller.abort()
  }, [author, isbnCoverUrl, shouldLookupByTitle, title])

  return (
    <div className={`book-cover book-cover-${size} cover-tone-${tone}${coverUrl && !imageFailed ? ' book-cover-with-image' : ''}`} role="img" aria-label={`Cover artwork for ${title}`}>
      {coverUrl && !imageFailed ? (
        <img
          className="book-cover-image"
          src={coverUrl}
          alt=""
          loading="lazy"
          decoding="async"
          referrerPolicy="no-referrer"
          onError={() => {
            if (isbnCoverUrl && fallbackKey !== lookupKey) {
              setFallbackKey(lookupKey)
              setCoverUrl(undefined)
              return
            }
            setImageFailed(true)
          }}
        />
      ) : (
        <>
          <span className="cover-index">SL / {String(id || 1).padStart(3, '0')}</span>
          <BookOpen className="cover-symbol" aria-hidden="true" />
          <span className="cover-title">{title}</span>
          {author && <span className="cover-author">{author}</span>}
          <span className="cover-genre">{genre || 'GENERAL COLLECTION'}</span>
        </>
      )}
    </div>
  )
}

export function Spinner({ label = 'Loading...' }: { label?: string }) {
  return (
    <div className="loading" role="status" aria-live="polite">
      <LoaderCircle className="spin" size={22} />
      <span>{label}</span>
    </div>
  )
}

export function ErrorState({ error, onRetry }: { error: string | ApiError | null; onRetry?: () => void }) {
  if (!error) return null
  const message = typeof error === 'string' ? error : error.message
  return (
    <div className="error-state" role="alert">
      <AlertCircle size={20} />
      <span>{message}</span>
      {onRetry && <button className="link-button" onClick={onRetry}>Try again</button>}
    </div>
  )
}

export function EmptyState({ title, text }: { title: string; text: string }) {
  return (
    <div className="empty-state">
      <div className="empty-mark"><BookOpen size={22} /></div>
      <div><h3>{title}</h3><p>{text}</p></div>
    </div>
  )
}

export function StatusBadge({ status }: { status: string }) {
  const normalized = status.toLowerCase()
  return <span className={`status status-${normalized}`}>{status.replace(/_/g, ' ')}</span>
}
