import { reactive } from 'vue'
import api from '../services/api'

const TOKEN_KEY = 'taskflow.token'

export const authState = reactive({
  user: null,
  ready: false,
})

export function setSession(token, user) {
  sessionStorage.setItem(TOKEN_KEY, token)
  authState.user = user
}

export function clearSession() {
  sessionStorage.removeItem(TOKEN_KEY)
  authState.user = null
}

export async function restoreSession() {
  const saved = sessionStorage.getItem(TOKEN_KEY)
  if (!saved) {
    authState.user = null
    authState.ready = true
    return
  }
  try {
    const { data } = await api.get('/auth/me')
    authState.user = data
  } catch {
    clearSession()
  } finally {
    authState.ready = true
  }
}

export async function login(email, password) {
  const { data } = await api.post('/auth/login', { email, password })
  setSession(data.access_token, data.user)
  return data.user
}

export async function registerAccount(payload) {
  await api.post('/auth/register', payload)
}

export function applyUser(user) {
  authState.user = user
}

export function homeFor(user = authState.user) {
  return user?.role === 'admin' ? '/admin' : '/app'
}
