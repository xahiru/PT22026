export function errorMessage(error, fallback = 'Something went wrong. Try again.') {
  if (!error?.response) {
    return 'The server could not be reached. Try again.'
  }
  const detail = error.response.data?.detail
  if (typeof detail === 'string') {
    return detail
  }
  if (Array.isArray(detail)) {
    const messages = detail.map((item) => item.msg).filter(Boolean)
    if (messages.length) {
      return messages.join(' ')
    }
  }
  return fallback
}

export function fieldErrors(error) {
  const detail = error?.response?.data?.detail
  if (!Array.isArray(detail)) {
    return {}
  }
  const errors = {}
  for (const item of detail) {
    const location = item.loc || []
    const field = location[location.length - 1]
    if (typeof field === 'string' && field !== 'body') {
      errors[field] = item.msg
    }
  }
  return errors
}
