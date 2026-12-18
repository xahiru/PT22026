import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import AppLayout from './components/AppLayout'
import ProtectedRoute from './components/ProtectedRoute'
import AuthPage from './pages/AuthPage'
import HomePage from './pages/HomePage'
import CataloguePage from './pages/CataloguePage'
import BookDetailsPage from './pages/BookDetailsPage'
import LoansPage from './pages/LoansPage'
import ProfilePage from './pages/ProfilePage'
import AdminDashboard from './pages/admin/AdminDashboard'
import AdminBooksPage from './pages/admin/AdminBooksPage'
import BookFormPage from './pages/admin/BookFormPage'
import AdminLoansPage from './pages/admin/AdminLoansPage'
import AdminUsersPage from './pages/admin/AdminUsersPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<AuthPage mode="login" />} />
        <Route path="/register" element={<AuthPage mode="register" />} />
        <Route element={<ProtectedRoute />}>
          <Route element={<AppLayout />}>
            <Route index element={<HomePage />} />
            <Route path="catalogue" element={<CataloguePage />} />
            <Route path="books/:id" element={<BookDetailsPage />} />
            <Route path="loans" element={<LoansPage />} />
            <Route path="history" element={<LoansPage history />} />
            <Route path="profile" element={<ProfilePage />} />
          </Route>
        </Route>
        <Route element={<ProtectedRoute admin />}>
          <Route element={<AppLayout />}>
            <Route path="admin" element={<AdminDashboard />} />
            <Route path="admin/books" element={<AdminBooksPage />} />
            <Route path="admin/books/new" element={<BookFormPage />} />
            <Route path="admin/books/:id/edit" element={<BookFormPage />} />
            <Route path="admin/loans" element={<AdminLoansPage />} />
            <Route path="admin/users" element={<AdminUsersPage />} />
          </Route>
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
