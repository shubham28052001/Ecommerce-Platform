import axios from 'axios'
import {
  clearStoredSession,
  getStoredSession,
  saveStoredSession,
} from './authSession.js'

const baseURL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000/api'
const api = axios.create({
  baseURL,
  headers: {
    'Content-Type': 'application/json',
  },
})

let refreshRequest

api.interceptors.request.use((config) => {
  const session = getStoredSession()
  if (session?.accessToken) {
    config.headers.Authorization = `Bearer ${session.accessToken}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    const requestUrl = originalRequest?.url || ''
    const isAuthRequest =
      requestUrl.includes('/auth/login') ||
      requestUrl.includes('/auth/register') ||
      requestUrl.includes('/auth/refresh-token')

    if (
      error.response?.status !== 401 ||
      !originalRequest ||
      originalRequest._retry ||
      isAuthRequest
    ) {
      return Promise.reject(error)
    }

    const session = getStoredSession()
    if (!session?.refreshToken) {
      return Promise.reject(error)
    }

    originalRequest._retry = true

    try {
      if (!refreshRequest) {
        refreshRequest = axios
          .post(
            `${baseURL}/auth/refresh-token`,
            {},
            {
              headers: {
                Authorization: `Bearer ${session.refreshToken}`,
              },
            },
          )
          .then((response) => {
            const latestSession = getStoredSession()
            if (!latestSession) {
              throw new Error('Authentication session is no longer available')
            }

            const updatedSession = {
              ...latestSession,
              accessToken: response.data.access_token,
            }
            saveStoredSession(updatedSession)
            return updatedSession.accessToken
          })
          .finally(() => {
            refreshRequest = null
          })
      }

      const accessToken = await refreshRequest
      originalRequest.headers.Authorization = `Bearer ${accessToken}`
      return await api(originalRequest)
    } catch (refreshError) {
      clearStoredSession(true)
      return Promise.reject(refreshError)
    }
  },
)

export default api