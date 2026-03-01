import axios from 'axios'
import type { ApiEnvelope } from '@/types/api'

const baseURL = import.meta.env.VITE_API_BASE_URL || '/api/v1'

type AuthHandlers = {
  onForceReset?: () => void
  onUnauthorized?: () => void
}

const handlers: AuthHandlers = {}

export function setAuthEventHandlers(next: AuthHandlers) {
  handlers.onForceReset = next.onForceReset
  handlers.onUnauthorized = next.onUnauthorized
}

export const http = axios.create({
  baseURL,
  withCredentials: true,
  timeout: 15000,
})

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('fund_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

http.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error?.response?.status
    const forceReset = Boolean(error?.response?.data?.data?.force_reset_pwd)

    if (status === 403 && forceReset) {
      handlers.onForceReset?.()
    }

    if (status === 401) {
      handlers.onUnauthorized?.()
    }

    return Promise.reject(error)
  },
)

export function unwrap<T>(payload: { data: ApiEnvelope<T> }): T {
  return payload.data.data
}
