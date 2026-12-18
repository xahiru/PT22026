import { api } from './client'
import type { DashboardSummary, Page, User } from '../types'

export const adminApi = {
  dashboard: () => api.get<DashboardSummary>('/dashboard/summary').then((r) => r.data),
  users: (page = 0, size = 20) =>
    api.get<Page<User>>('/users', { params: { page, size } }).then((r) => r.data),
}
