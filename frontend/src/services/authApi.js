import api from './api.js'

export function login(email, password) {
  return api.post('/auth/login', { email, password })
}

export function register(fullName, email, password) {
  return api.post('/auth/register', {
    full_name: fullName,
    email,
    password,
  })
}
