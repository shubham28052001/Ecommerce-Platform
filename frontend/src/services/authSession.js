export const SESSION_STORAGE_KEY = 'ecommerce-session'

export function getStoredSession() {
  const storedSession = localStorage.getItem(SESSION_STORAGE_KEY)
  if (!storedSession) return null

  try {
    const session = JSON.parse(storedSession)
    if (session?.user && session?.accessToken && session?.refreshToken) {
      return session
    }
  } catch {
    localStorage.removeItem(SESSION_STORAGE_KEY)
    return null
  }

  localStorage.removeItem(SESSION_STORAGE_KEY)
  return null
}

export function saveStoredSession(session) {
  localStorage.setItem(SESSION_STORAGE_KEY, JSON.stringify(session))
}

export function clearStoredSession(notify = false) {
  localStorage.removeItem(SESSION_STORAGE_KEY)
  if (notify) {
    window.dispatchEvent(new Event('auth:session-expired'))
  }
}
