import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import type { User } from '../types'
import { authApi } from '../api/authApi'

interface AuthContextValue {
  user: User | null
  loading: boolean
  login: (email: string, password: string) => Promise<User>
  register: (name: string, email: string, password: string) => Promise<User>
  logout: () => void
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('smartlib_token')
    if (!token) {
      setLoading(false)
      return
    }
    authApi.me()
      .then(setUser)
      .catch(() => {
        localStorage.removeItem('smartlib_token')
        localStorage.removeItem('smartlib_user')
      })
      .finally(() => setLoading(false))
  }, [])

  const saveAuth = (auth: Awaited<ReturnType<typeof authApi.login>>) => {
    localStorage.setItem('smartlib_token', auth.token)
    localStorage.setItem('smartlib_user', JSON.stringify(auth.user))
    setUser(auth.user)
    return auth.user
  }

  const value: AuthContextValue = {
    user,
    loading,
    login: async (email, password) => saveAuth(await authApi.login(email, password)),
    register: async (name, email, password) => saveAuth(await authApi.register(name, email, password)),
    logout: () => {
      localStorage.removeItem('smartlib_token')
      localStorage.removeItem('smartlib_user')
      setUser(null)
    },
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth must be used inside AuthProvider')
  return context
}
