import { reactive } from 'vue'

export const toasts = reactive([])

export function pushToast(message, tone = 'success') {
  const id = crypto.randomUUID()
  toasts.push({ id, message, tone })
  window.setTimeout(() => dismissToast(id), 3200)
}

export function dismissToast(id) {
  const index = toasts.findIndex((item) => item.id === id)
  if (index >= 0) {
    toasts.splice(index, 1)
  }
}
