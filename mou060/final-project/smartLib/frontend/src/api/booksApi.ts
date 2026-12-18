import { api } from './client'
import type { Book, BookRequest, Page } from '../types'

export interface BookFilters {
  page?: number
  size?: number
  q?: string
  genre?: string
  available?: boolean
  includeArchived?: boolean
  sort?: string
}

export const booksApi = {
  list: (filters: BookFilters = {}) =>
    api.get<Page<Book>>('/books', { params: filters }).then((r) => r.data),
  genres: () => api.get<string[]>('/books/genres').then((r) => r.data),
  get: (id: number) => api.get<Book>(`/books/${id}`).then((r) => r.data),
  create: (body: BookRequest) => api.post<Book>('/books', body).then((r) => r.data),
  update: (id: number, body: BookRequest) => api.put<Book>(`/books/${id}`, body).then((r) => r.data),
  delete: (id: number) =>
    api.delete<{ id: number; result: 'DELETED' | 'ARCHIVED' }>(`/books/${id}`).then((r) => r.data),
  restore: (id: number) => api.patch<Book>(`/books/${id}/restore`).then((r) => r.data),
  predictGenre: (title: string, description: string) =>
    api.post<{ predictedGenre: string; confidence: number }>('/books/predict-genre', { title, description }).then((r) => r.data),
}
