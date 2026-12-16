import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem('taskflow.token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const status = error.response?.status
    const url = error.config?.url || ''
    const signingIn = url.includes('/auth/login') || url.includes('/auth/register')
    if (status === 401 && !signingIn) {
      sessionStorage.removeItem('taskflow.token')
      const { authState } = await import('../stores/auth')
      authState.user = null
      const routerModule = await import('../router')
      const current = routerModule.default.currentRoute.value
      const needsAuth = current.matched.some((record) => record.meta.requiresAuth)
      if (needsAuth) {
        routerModule.default.push({ name: 'login' })
      }
    }
    return Promise.reject(error)
  },
)

export default api
