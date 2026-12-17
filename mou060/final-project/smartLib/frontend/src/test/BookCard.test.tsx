import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, describe, expect, it, vi } from 'vitest'
import BookCard from '../components/BookCard'
import type { Book } from '../types'

const book: Book = {
  id: 1,
  title: 'The Example Book',
  author: 'A. Reader',
  isbn: '978-0-306-40615-7',
  genre: 'Fantasy',
  predictedGenre: 'Fantasy',
  predictedGenreConfidence: 0.87,
  totalCopies: 2,
  availableCopies: 2,
  available: true,
  archived: false,
  createdAt: '2026-01-01T00:00:00Z',
  updatedAt: '2026-01-01T00:00:00Z',
}

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

describe('BookCard', () => {
  it('loads a book cover by ISBN', () => {
    render(
      <MemoryRouter>
        <BookCard book={book} />
      </MemoryRouter>,
    )

    expect(screen.getByRole('img', { name: 'Cover artwork for The Example Book' })).toHaveClass('book-cover-with-image')
    expect(document.querySelector('.book-cover-image')).toHaveAttribute(
      'src',
      'https://covers.openlibrary.org/b/isbn/9780306406157-L.jpg?default=false',
    )
  })

  it('looks up a cover by title and author when ISBN is missing', async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ docs: [{ cover_i: 4242 }] }),
    })
    vi.stubGlobal('fetch', fetchMock)

    render(
      <MemoryRouter>
        <BookCard book={{ ...book, isbn: undefined }} />
      </MemoryRouter>,
    )

    await waitFor(() => {
      expect(document.querySelector('.book-cover-image')).toHaveAttribute(
        'src',
        'https://covers.openlibrary.org/b/id/4242-L.jpg?default=false',
      )
    })
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining('title=The+Example+Book'),
      expect.objectContaining({ headers: { Accept: 'application/json' } }),
    )
  })

  it('looks up a title cover when the ISBN has no image', async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ docs: [{ cover_i: 4242 }] }),
    })
    vi.stubGlobal('fetch', fetchMock)

    const { container } = render(
      <MemoryRouter>
        <BookCard book={book} />
      </MemoryRouter>,
    )

    fireEvent.error(container.querySelector('.book-cover-image')!)
    await waitFor(() => {
      expect(document.querySelector('.book-cover-image')).toHaveAttribute(
        'src',
        'https://covers.openlibrary.org/b/id/4242-L.jpg?default=false',
      )
    })
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining('author=A.+Reader'),
      expect.objectContaining({ headers: { Accept: 'application/json' } }),
    )
  })

  it('falls back to the designed cover when ISBN and title lookup have no image', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ docs: [] }),
    }))

    const { container } = render(
      <MemoryRouter>
        <BookCard book={book} />
      </MemoryRouter>,
    )

    fireEvent.error(container.querySelector('.book-cover-image')!)
    await waitFor(() => expect(screen.getByText('SL / 001')).toBeInTheDocument())
  })

  it('shows a saved genre prediction score to catalogue users', () => {
    const { container } = render(
      <MemoryRouter>
        <BookCard book={book} />
      </MemoryRouter>,
    )

    expect(within(container).getByText(/AI genre suggestion:/)).toBeInTheDocument()
    expect(within(container).getByText('Fantasy', { selector: 'strong' })).toBeInTheDocument()
    expect(within(container).getByText('Model confidence: 87% (not a calibrated probability)')).toBeInTheDocument()
  })

  it('does not show a score when the book has no saved prediction', () => {
    const { container } = render(
      <MemoryRouter>
        <BookCard book={{ ...book, predictedGenreConfidence: undefined }} />
      </MemoryRouter>,
    )

    expect(within(container).queryByText(/confidence/)).not.toBeInTheDocument()
  })
})
