import { api } from './client'
import type { Loan, LoanStatus, Page } from '../types'

export const loansApi = {
  borrow: (bookId: number) => api.post<Loan>('/loans', { bookId }).then((r) => r.data),
  my: (status?: LoanStatus, page = 0, size = 20) =>
    api.get<Page<Loan>>('/loans/my', { params: { status, page, size } }).then((r) => r.data),
  all: (status?: LoanStatus, page = 0, size = 20) =>
    api.get<Page<Loan>>('/loans', { params: { status, page, size } }).then((r) => r.data),
  returnLoan: (id: number) => api.patch<Loan>(`/loans/${id}/return`).then((r) => r.data),
}
