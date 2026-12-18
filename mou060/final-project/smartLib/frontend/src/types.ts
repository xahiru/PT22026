export type Role = 'USER' | 'ADMIN'

export interface User {
  id: number
  name: string
  email: string
  role: Role
  createdAt: string
}

export interface AuthResponse {
  token: string
  tokenType: string
  expiresAt: string
  user: User
}

export interface Page<T> {
  content: T[]
  page: number
  size: number
  totalElements: number
  totalPages: number
  first: boolean
  last: boolean
}

export interface Book {
  id: number
  title: string
  author: string
  description?: string
  isbn?: string
  publicationYear?: number
  genre?: string
  predictedGenre?: string
  predictedGenreConfidence?: number
  totalCopies: number
  availableCopies: number
  available: boolean
  archived: boolean
  createdAt: string
  updatedAt: string
}

export interface BookRequest {
  title: string
  author: string
  description?: string
  isbn?: string
  publicationYear?: number
  genre?: string
  predictedGenre?: string
  predictedGenreConfidence?: number
  totalCopies: number
  availableCopies?: number
}

export type LoanStatus = 'ACTIVE' | 'OVERDUE' | 'RETURNED'

export interface Loan {
  id: number
  bookId: number
  bookTitle: string
  bookAuthor: string
  userId: number
  userName: string
  userEmail: string
  borrowedAt: string
  dueAt: string
  returnedAt?: string
  status: LoanStatus
}

export interface DashboardSummary {
  totalBooks: number
  availableBooks: number
  totalCopies: number
  availableCopies: number
  activeLoans: number
  overdueLoans: number
  registeredUsers: number
}

export interface ApiError {
  status: number
  error: string
  message: string
  path?: string
  fieldErrors?: { field: string; message: string }[]
}
