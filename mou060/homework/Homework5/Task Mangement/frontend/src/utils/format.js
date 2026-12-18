export const STATUS_OPTIONS = [
  { value: 'todo', label: 'To do' },
  { value: 'in_progress', label: 'In progress' },
  { value: 'completed', label: 'Completed' },
]

export const PRIORITY_OPTIONS = [
  { value: 'low', label: 'Low' },
  { value: 'medium', label: 'Medium' },
  { value: 'high', label: 'High' },
]

export function statusLabel(value) {
  return STATUS_OPTIONS.find((item) => item.value === value)?.label || value
}

export function priorityLabel(value) {
  return PRIORITY_OPTIONS.find((item) => item.value === value)?.label || value
}

export function firstName(fullName) {
  const part = String(fullName || '').trim().split(/\s+/)[0]
  return part || 'there'
}

export function formatDate(value) {
  if (!value) {
    return 'No due date'
  }
  const [year, month, day] = String(value).split('-').map(Number)
  if (!year || !month || !day) {
    return value
  }
  return new Date(year, month - 1, day).toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

export function formatTimestamp(value) {
  if (!value) {
    return ''
  }
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) {
    return ''
  }
  return date.toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

export function roleLabel(role) {
  return role === 'admin' ? 'Admin' : 'User'
}

export function passwordIssue(password) {
  if (password.length < 8) {
    return 'Password must be at least 8 characters.'
  }
  if (password.length > 128) {
    return 'Password must be at most 128 characters.'
  }
  if (!/[A-Za-z]/.test(password)) {
    return 'Password must include at least one letter.'
  }
  if (!/\d/.test(password)) {
    return 'Password must include at least one number.'
  }
  return ''
}
