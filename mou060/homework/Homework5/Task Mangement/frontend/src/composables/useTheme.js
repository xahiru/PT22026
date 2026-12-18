import { ref } from 'vue'

const STORAGE_KEY = 'taskflow-theme'

export const theme = ref(document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light')

function applyTheme(value) {
  theme.value = value
  document.documentElement.setAttribute('data-theme', value)
  const meta = document.querySelector('meta[name="theme-color"]')
  if (meta) {
    meta.setAttribute('content', value === 'dark' ? '#11161d' : '#f5f6f8')
  }
}

export function initTheme() {
  const stored = localStorage.getItem(STORAGE_KEY)
  if (stored === 'light' || stored === 'dark') {
    applyTheme(stored)
    return
  }
  const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
  applyTheme(prefersDark ? 'dark' : 'light')
}

export function toggleTheme() {
  const next = theme.value === 'dark' ? 'light' : 'dark'
  localStorage.setItem(STORAGE_KEY, next)
  applyTheme(next)
}

export function useTheme() {
  return { theme, toggleTheme }
}
