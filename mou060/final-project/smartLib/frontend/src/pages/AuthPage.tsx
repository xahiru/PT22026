import { ArrowUpRight, BookOpen, Eye, EyeOff } from 'lucide-react'
import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import type { ApiError } from '../types'

export default function AuthPage({ mode }: { mode: 'login' | 'register' }) {
  const isLogin = mode === 'login'
  const { login, register } = useAuth()
  const navigate = useNavigate()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({})
  const [submitting, setSubmitting] = useState(false)

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    setError('')
    setFieldErrors({})
    const nextErrors: Record<string, string> = {}
    if (!isLogin && name.trim().length < 1) nextErrors.name = 'Name is required'
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) nextErrors.email = 'Enter a valid email'
    if (password.length < 8) nextErrors.password = 'Password must be at least 8 characters'
    if (!isLogin && password !== confirm) nextErrors.confirm = 'Passwords do not match'
    if (Object.keys(nextErrors).length) {
      setFieldErrors(nextErrors)
      return
    }

    setSubmitting(true)
    try {
      const user = isLogin ? await login(email, password) : await register(name, email, password)
      navigate(user.role === 'ADMIN' ? '/admin' : '/', { replace: true })
    } catch (caught) {
      const apiError = caught as ApiError
      setError(apiError.message || 'Unable to complete the request.')
      if (apiError.fieldErrors) {
        setFieldErrors(Object.fromEntries(apiError.fieldErrors.map((item) => [item.field, item.message])))
      }
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="auth-page">
      <section className="auth-manifesto">
        <Link className="auth-brand" to="/">
          <span className="brand-mark large"><BookOpen size={24} /></span>
          <strong>SMART<span>LIB</span></strong>
        </Link>
        <div className="auth-manifesto-copy">
          <p className="eyebrow">A LIBRARY FOR THE CURIOUS</p>
          <h2>Follow<br />the <span>footnotes.</span></h2>
          <p>Discover the next idea worth staying up for.</p>
        </div>
        <span className="auth-manifesto-stamp">READ<br />WIDELY<br /><ArrowUpRight size={32} /></span>
        <div className="auth-footer-mark">SMARTLIB / CAMPUS LIBRARY SYSTEM</div>
      </section>
      <div className="auth-form-side">
        <div className="auth-mobile-brand"><BookOpen size={21} /> SMARTLIB</div>
        <div className="auth-card">
          <p className="eyebrow">{isLogin ? 'MEMBER ACCESS / 01' : 'NEW READER / 02'}</p>
          <h1>{isLogin ? 'Good to have you back.' : 'Make room for ideas.'}</h1>
          <p className="auth-intro">{isLogin ? 'Sign in to pick up where you left off.' : 'Create your reader account to explore the collection.'}</p>
          {error && <div className="form-error" role="alert">{error}</div>}
          <form onSubmit={submit} noValidate>
            {!isLogin && (
              <label>
                Full name
                <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Alex Morgan" />
                {fieldErrors.name && <small className="field-error">{fieldErrors.name}</small>}
              </label>
            )}
            <label>
              Email address
              <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@example.com" autoComplete="email" />
              {fieldErrors.email && <small className="field-error">{fieldErrors.email}</small>}
            </label>
            <label>
              Password
              <div className="password-input">
                <input type={showPassword ? 'text' : 'password'} value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Minimum 8 characters" autoComplete={isLogin ? 'current-password' : 'new-password'} />
                <button type="button" aria-label={showPassword ? 'Hide password' : 'Show password'} onClick={() => setShowPassword(!showPassword)}>
                  {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </div>
              {fieldErrors.password && <small className="field-error">{fieldErrors.password}</small>}
            </label>
            {!isLogin && (
              <label>
                Confirm password
                <input type={showPassword ? 'text' : 'password'} value={confirm} onChange={(e) => setConfirm(e.target.value)} placeholder="Re-enter password" autoComplete="new-password" />
                {fieldErrors.confirm && <small className="field-error">{fieldErrors.confirm}</small>}
              </label>
            )}
            <button className="primary-button full" type="submit" aria-label={isLogin ? 'Sign in' : 'Create account'} disabled={submitting}>
              {submitting ? 'PLEASE WAIT...' : isLogin ? 'SIGN IN TO SMARTLIB' : 'CREATE READER ACCOUNT'} <ArrowUpRight size={17} />
            </button>
          </form>
          <p className="auth-switch">
            {isLogin ? 'New to SmartLib?' : 'Already have an account?'}
            <Link to={isLogin ? '/register' : '/login'}>{isLogin ? 'Create an account' : 'Sign in'}</Link>
          </p>
        </div>
      </div>
    </div>
  )
}
