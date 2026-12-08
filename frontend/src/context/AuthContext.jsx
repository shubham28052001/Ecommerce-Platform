import { createContext, useContext, useEffect, useState } from 'react'
import { login as loginRequest, register as registerRequest } from '../services/authApi.js'
import {
  getStoredSession,
  saveStoredSession,
} from '../services/authSession.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [session, setSession] = useState(getStoredSession)

  useEffect(() => {
    function handleSessionExpired() {
      setSession(null)
    }

    window.addEventListener('auth:session-expired', handleSessionExpired)
    return () => {
      window.removeEventListener('auth:session-expired', handleSessionExpired)
    }
  }, [])

  async function login(email, password) {
    const response = await loginRequest(email, password)
    const { user, tokens } = response.data.data
    const nextSession = {
      user,
      accessToken: tokens.access_token,
      refreshToken: tokens.refresh_token,
    }

    saveStoredSession(nextSession)
    setSession(nextSession)
    return user
  }

  async function register(fullName, email, password) {
    const response = await registerRequest(fullName, email, password)
    return response.data.data.email_sent
  }

  return (
    <AuthContext.Provider value={{ user: session?.user ?? null, login, register }}>
      {children}
    </AuthContext.Provider>
  )
}


export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}